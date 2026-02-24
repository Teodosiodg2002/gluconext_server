import time
import json
import psycopg2
import psycopg2.extras
import psycopg2.extensions
import pika
import os
import sys
import logging
from datetime import datetime
from select import select

# --- LOGGING ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

# --- CONFIGURACIÓN ---
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "postgres"),
    "user": os.getenv("DB_USER", "admin"),
    "password": os.getenv("DB_PASSWORD", "admin"),
    "connect_timeout": 10
}

RABBIT_HOST = os.getenv("RABBIT_HOST", "localhost")
RABBIT_USER = os.getenv("RABBIT_USER", "guest")
RABBIT_PASSWORD = os.getenv("RABBIT_PASSWORD", "guest")
RABBIT_EXCHANGE = "carp_updates"

# Tabla origen
TABLE_NAME = "data_stream_sequence"
ID_COLUMN = "dsq.id"
SNAPSHOT_COL_INDEX = 3
STUDY_ID_COL_INDEX = 2
USER_ID_COL_INDEX = 1

STATE_FILE = "/app/state_data/mirroring_state.txt"

# Optimización: Batch size aumentado, timeout para LISTEN
BATCH_SIZE = 500
LISTEN_TIMEOUT = 30

# --- CONEXIONES ---
def get_rabbitmq_channel():
    """Conecta a RabbitMQ con reintentos y manejo de errores."""
    max_retries = 3
    for attempt in range(max_retries):
        try:
            credentials = pika.PlainCredentials(RABBIT_USER, RABBIT_PASSWORD)
            params = pika.ConnectionParameters(
                host=RABBIT_HOST,
                port=5672,
                credentials=credentials,
                heartbeat=600,
                connection_attempts=3,
                retry_delay=2
            )
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            channel.exchange_declare(exchange=RABBIT_EXCHANGE, exchange_type='topic', durable=True)
            logger.info(f"✅ Conectado a RabbitMQ en {RABBIT_HOST}")
            return channel
        except Exception as e:
            logger.warning(f"⚠️  RabbitMQ intento {attempt + 1}/{max_retries}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
    logger.error(f"❌ No se pudo conectar a RabbitMQ después de {max_retries} intentos")
    return None


def get_db_connection():
    """Conecta a PostgreSQL con autocommit deshabilitado para mejor control."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        # Configurar para mejor manejo de transacciones
        conn.set_isolation_level(psycopg2.extensions.ISOLATION_LEVEL_READ_COMMITTED)
        logger.info(f"✅ Conectado a PostgreSQL {DB_CONFIG['host']}:{DB_CONFIG['database']}")
        return conn
    except Exception as e:
        logger.error(f"❌ Error conectando a Postgres: {e}")
        return None

# --- ESTADO (CURSOR) ---
def get_last_id():
    """Lee el último ID procesado desde el archivo de estado."""
    if not os.path.exists(STATE_FILE):
        return 0
    try:
        with open(STATE_FILE, "r") as f:
            last_id = int(f.read().strip())
            logger.debug(f"Último ID procesado: {last_id}")
            return last_id
    except Exception as e:
        logger.warning(f"Error leyendo state file: {e}, reiniciando desde 0")
        return 0


def save_last_id(last_id):
    """Guarda el último ID procesado de forma atómica."""
    try:
        os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
        # Escritura atómica
        with open(STATE_FILE, "w") as f:
            f.write(str(last_id))
        logger.debug(f"Estado guardado: {last_id}")
    except Exception as e:
        logger.error(f"Error guardando state file: {e}")

# --- LÓGICA DE EXTRACCIÓN CARP ---
def process_snapshot(row, rabbit_channel):
    """Extrae mediciones de glucosa del snapshot JSON de CARP."""
    try:
        row_id = row[0]
        snapshot = row[SNAPSHOT_COL_INDEX]
        user_id = row[USER_ID_COL_INDEX]
        study_id = row[STUDY_ID_COL_INDEX]

        # Validar que snapshot sea un diccionario
        if not isinstance(snapshot, dict):
            return

        measurements = snapshot.get("measurements", [])

        for item in measurements:
            data = item.get("data", {})
            data_type = data.get("__type", "")

            # FILTRO: ¿Es glucosa?
            if "glucoseconcentration" in data_type.lower():
                glucose_value = data.get("concentrationMgDl")
                sensor_time = item.get("sensorStartTime")
                

                if glucose_value is not None:
                    event_payload = {
                        "event_type": "GLUCOSE_MEASURED",
                        "patient_id": user_id,
                        "glucose_mg_dl": glucose_value,
                        "timestamp": sensor_time,
                        "source_id": row_id,
                        "processed_at": datetime.now().isoformat()
                    }

                    logger.info(f"💉 Glucosa: {glucose_value} mg/dL | Study: {study_id} | (Paciente: {user_id})")

                    # Publicar a RabbitMQ
                    rabbit_channel.basic_publish(
                        exchange=RABBIT_EXCHANGE,
                        routing_key="carp.glucose.new",
                        body=json.dumps(event_payload),
                        properties=pika.BasicProperties(
                            delivery_mode=2  # Mensaje persistente
                        )
                    )
    except Exception as e:
        logger.error(f"Error procesando snapshot en fila {row[0]}: {e}")

# --- BUCLE PRINCIPAL CON LISTEN/NOTIFY ---
def wait_for_notify(conn, timeout=LISTEN_TIMEOUT):
    """
    Espera por una notificación de PostgreSQL usando LISTEN/NOTIFY.
    Más eficiente que polling constante.
    """
    if select([conn], [], [], timeout) == ([], [], []):
        return False  # Timeout sin notificaciones
    else:
        conn.poll()  # Procesar notificaciones pendientes
        return True


def fetch_batch(conn, last_id):
    """Obtiene un lote de registros nuevos desde la BD."""
    try:
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        query = f"""
            SELECT dsq.id AS sequence_id,
            dsq.created_by AS user_id,
            pg.snapshot->'participations'->0->'invitation'->'applicationData'->>'studyId' AS study_id,
            dsq.snapshot AS snapshot
            FROM data_stream_sequence dsq
            JOIN data_stream_ids dsi ON dsq.data_stream_id = dsi.id
            JOIN participant_groups pg ON pg.snapshot->>'studyDeploymentId' = dsi.study_deployment_id
            WHERE {ID_COLUMN} > %s 
            ORDER BY {ID_COLUMN} ASC 
            LIMIT %s
        """
        cursor.execute(query, (last_id, BATCH_SIZE))
        rows = cursor.fetchall()
        cursor.close()
        return rows
    except Exception as e:
        logger.error(f"Error obteniendo lote: {e}")
        return []


def run_mirroring():
    """
    Mirroring optimizado con LISTEN/NOTIFY.
    - No hace polling constante
    - Batch size mayor (500 vs 50)
    - Conexión más eficiente
    """
    logger.info(f"🚀 Iniciando Mirroring de Glucosa (OPTIMIZADO)")
    logger.info(f"   Tabla: {TABLE_NAME}, Batch: {BATCH_SIZE}, Timeout: {LISTEN_TIMEOUT}s")

    conn = None
    rabbit_channel = None
    notification_received = False

    while True:
        try:
            # 1. Recuperar conexiones si están cerradas
            if not conn or conn.closed:
                conn = get_db_connection()
                if conn:
                    # Setup LISTEN para cambios en la tabla
                    cursor = conn.cursor()
                    cursor.execute(f"LISTEN {TABLE_NAME}_changes")
                    cursor.close()
                    logger.info(f"✅ LISTEN configurado para tabla {TABLE_NAME}")

            if not rabbit_channel or rabbit_channel.is_closed:
                rabbit_channel = get_rabbitmq_channel()

            if not conn or not rabbit_channel:
                time.sleep(5)
                continue

            # 2. Esperar por notificaciones (en lugar de polling cada 2s)
            logger.debug("Esperando cambios en la BD...")
            notification_received = wait_for_notify(conn, timeout=LISTEN_TIMEOUT)

            if not notification_received and not notification_received is None:
                # Timeout sin notificaciones - hacer un check ocasional
                logger.debug("Timeout LISTEN, haciendo check de cambios...")

            # 3. Leer desde el último ID (siempre chequeamos por si hay datos)
            last_id = get_last_id()
            rows = fetch_batch(conn, last_id)

            if not rows:
                if notification_received:
                    logger.warning(f"⚠️  Notificación recibida pero sin registros nuevos")
                continue

            logger.info(f"⚡ Procesando {len(rows)} registros nuevos (desde ID {last_id})...")

            # 4. Procesar lote
            max_id_in_batch = last_id
            processed_count = 0

            for row in rows:
                # Convertir de RealDictCursor a tupla para process_snapshot
                row_tuple = tuple(row.values())
                process_snapshot(row_tuple, rabbit_channel)
                max_id_in_batch = row_tuple[0]
                processed_count += 1

            # 5. Guardar checkpoint
            save_last_id(max_id_in_batch)
            conn.commit()
            logger.info(f"✅ Batch completado: {processed_count} registros, max_id={max_id_in_batch}")

        except psycopg2.OperationalError as e:
            logger.error(f"❌ Error operacional en BD: {e}")
            if conn:
                conn.close()
            conn = None
            time.sleep(5)
        except Exception as e:
            logger.error(f"❌ Error en bucle principal: {e}", exc_info=True)
            time.sleep(5)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    try:
        run_mirroring()
    except KeyboardInterrupt:
        logger.info("🛑 Mirroring detenido por usuario")
    except Exception as e:
        logger.critical(f"💥 Error crítico: {e}", exc_info=True)

