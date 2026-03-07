import time
import json
import psycopg2
import psycopg2.extras
import psycopg2.extensions
import pika
import sys
import logging
from datetime import datetime
from select import select

from config.database_settings import DatabaseSettings
from config.rabbitmq_settings import RabbitMQSettings
from out.id_manager import get_last_id, save_last_id

# --- LOGGING ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

# --- CONFIGURACIÓN ---
database_settings = DatabaseSettings()
DB_CONFIG = {
    "host": database_settings.db_host,
    "port": database_settings.db_port,
    "database": database_settings.db_name,
    "user": database_settings.db_user,
    "password": database_settings.db_password,
    "connect_timeout": 30
}

rabbitmq_settings = RabbitMQSettings()

# Tabla origen
TABLE_NAME = "data_stream_sequence"
ID_COLUMN = "dsq.id"

BATCH_SIZE = 500
LISTEN_TIMEOUT = 30

def get_rabbitmq_connection():
    """
    Conecta a RabbitMQ. Retorna (connection, channel) para que el caller
    pueda cerrar la conexión explícitamente cuando corresponda.
    """
    max_retries = 3
    for attempt in range(max_retries):
        try:
            credentials = pika.PlainCredentials(rabbitmq_settings.rabbit_user, rabbitmq_settings.rabbit_password)
            params = pika.ConnectionParameters(
                host=rabbitmq_settings.rabbit_host,
                port=5672,
                credentials=credentials,
                heartbeat=600,
                connection_attempts=3,
                retry_delay=2
            )
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            channel.exchange_declare(exchange=rabbitmq_settings.exchange_name, exchange_type='topic', durable=True)
            logger.info(f"✅ Conectado a RabbitMQ en {rabbitmq_settings.rabbit_host}")
            return connection, channel
        except Exception as e:
            logger.warning(f"⚠️  RabbitMQ intento {attempt + 1}/{max_retries}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
    logger.error(f"❌ No se pudo conectar a RabbitMQ después de {max_retries} intentos")
    return None, None

def get_db_connection():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.set_isolation_level(psycopg2.extensions.ISOLATION_LEVEL_READ_COMMITTED)
        logger.info(f"✅ Conectado a PostgreSQL {DB_CONFIG['host']}:{DB_CONFIG['database']}")
        return conn
    except Exception as e:
        logger.error(f"❌ Error conectando a Postgres: {e}")
        return None

def extract_glucose_events(rows):
    events = []
    for row in rows:
        try:
            row_id = row["sequence_id"]
            snapshot = row["snapshot"]
            user_id = row["user_id"]
            study_id = row["study_id"]

            if not isinstance(snapshot, dict):
                continue

            for item in snapshot.get("measurements", []):
                data = item.get("data", {})
                data_type = data.get("__type", "")

                if "glucoseconcentration" in data_type.lower():
                    glucose_value = data.get("concentrationMgDl")
                    sensor_time = item.get("sensorStartTime")

                    if glucose_value is not None:
                        event_payload = {
                            "event_type": "GLUCOSE_MEASURED",
                            "patient_id": user_id,
                            "glucose_mg_dl": glucose_value,
                            "study_id": study_id,
                            "timestamp": sensor_time,
                            "source_id": row_id,
                            "received_at": datetime.now().isoformat()
                        }
                        events.append((event_payload, row_id))
                        logger.debug(
                            f"💉 Glucosa extraída: {glucose_value} mg/dL | Estudio: {study_id} | (Paciente: {user_id})"
                        )
        except Exception as e:
            logger.error(f"Error extrayendo snapshot en fila {row.get('sequence_id', '?')}: {e}")
    return events


def publish_events(events, rabbit_channel):
    for event_payload, _ in events:
        rabbit_channel.basic_publish(
            exchange=rabbitmq_settings.exchange_name,
            routing_key="carp.glucose.new",
            body=json.dumps(event_payload),
            properties=pika.BasicProperties(delivery_mode=2)
        )


def fetch_batch(conn, last_id):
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

def wait_for_notify(conn, timeout=LISTEN_TIMEOUT):
    logger.debug("Esperando cambios en la BD...")

    if select([conn], [], [], timeout) == ([], [], []):
        logger.debug("Timeout de notificación, haciendo check de cambios...")
    else:
        conn.poll()

def run_mirroring():
    logger.info(f"🚀 Iniciando Mirroring de Glucosa")

    conn = None
    rabbit_connection = None
    rabbit_channel = None

    try:
        while True:
            try:
                if not conn or conn.closed:
                    conn = get_db_connection()
                    if conn:
                        cursor = conn.cursor()
                        cursor.execute(f"LISTEN {TABLE_NAME}_changes")
                        cursor.close()
                        logger.info(f"✅ Escuchando cambios en la tabla {TABLE_NAME}")

                if not rabbit_connection or not rabbit_connection.is_open:
                    if rabbit_connection:
                        try:
                            rabbit_connection.close()
                        except Exception:
                            pass
                    rabbit_connection, rabbit_channel = get_rabbitmq_connection()

                if not conn or not rabbit_channel:
                    time.sleep(5)
                    continue

                wait_for_notify(conn, timeout=LISTEN_TIMEOUT)

                last_id = get_last_id()
                rows = fetch_batch(conn, last_id)
                if not rows:
                    continue

                logger.debug(f"Procesando {len(rows)} registros nuevos (desde ID {last_id})...")

                events = extract_glucose_events(rows)
                publish_events(events, rabbit_channel)

                max_id_in_batch = rows[-1]["sequence_id"] if rows else last_id
                save_last_id(max_id_in_batch)

                logger.debug(f"✅ Batch completado: {len(events)} eventos publicados, max_id={max_id_in_batch}")

            except psycopg2.OperationalError as e:
                logger.error(f"❌ Error operacional en BD: {e}")
                if conn:
                    conn.close()
                conn = None
                time.sleep(5)
            except Exception as e:
                logger.error(f"❌ Error en bucle principal: {e}", exc_info=True)
                time.sleep(5)
    finally:
        if rabbit_connection and rabbit_connection.is_open:
            try:
                rabbit_connection.close()
                logger.info("🔌 Conexión RabbitMQ cerrada")
            except Exception:
                pass

if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    try:
        run_mirroring()
    except KeyboardInterrupt:
        logger.info("🛑 Mirroring detenido por usuario")
    except Exception as e:
        logger.critical(f"💥 Error crítico: {e}", exc_info=True)

