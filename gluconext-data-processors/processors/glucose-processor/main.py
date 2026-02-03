import os
import time
import json
import psycopg2
import pika
from datetime import datetime

# --- CONFIGURACIÓN ---
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "carp_predictions"),
    "user": os.getenv("DB_USER", "admin"),
    "password": os.getenv("DB_PASSWORD", "admin")
}

# RabbitMQ
RABBIT_HOST = os.getenv("RABBIT_HOST", "localhost")
RABBIT_USER = os.getenv("RABBIT_USER", "guest")
RABBIT_PASSWORD = os.getenv("RABBIT_PASSWORD", "guest")
EXCHANGE_NAME = "carp_updates"
QUEUE_NAME = "glucose_processing_queue" # Nombre de la cola de entrada

# --- BASE DE DATOS ---
def init_db():
    """Crea la tabla de destino si no existe"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Creamos una tabla específica para este microservicio
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS processed_glucose (
                id SERIAL PRIMARY KEY,
                patient_id VARCHAR(100),
                glucose_value FLOAT,
                timestamp TIMESTAMP,
                received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.commit()
        cursor.close()
        conn.close()
        print("✅ Tabla 'processed_glucose' lista para recibir datos.")
    except Exception as e:
        print(f"❌ Error iniciando DB: {e}")

def save_glucose(data):
    """Guarda el dato en Postgres convirtiendo el timestamp"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # 1. CONVERSIÓN DE TIMESTAMP
        raw_timestamp = data.get('timestamp') # Viene en milisegundos (ej: 1765481125478)
        
        if raw_timestamp:
            # Dividimos por 1000 para pasar de milisegundos a segundos
            # y creamos un objeto fecha de Python
            timestamp_obj = datetime.fromtimestamp(raw_timestamp / 1000.0)
        else:
            # Si no viene fecha, usamos la actual
            timestamp_obj = datetime.now()

        # 2. INSERTAR
        cursor.execute("""
            INSERT INTO processed_glucose (patient_id, glucose_value, timestamp)
            VALUES (%s, %s, %s)
        """, (
            data.get('patient_id'),
            data.get('glucose_mg_dl'),
            timestamp_obj  # <--- Ahora pasamos un objeto fecha, no un número
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        print(f"💾 Guardado en DB: {data.get('glucose_mg_dl')} mg/dL ({timestamp_obj})")
        
    except Exception as e:
        print(f"⚠️ Error guardando en DB: {e}")

# --- RABBITMQ CONSUMER ---
def callback(ch, method, properties, body):
    """Esta función se ejecuta cada vez que llega un mensaje"""
    try:
        message = json.loads(body)
        print(f"📥 Recibido evento de glucosa: {message}")
        
        # Aquí guardamos en la base de datos
        save_glucose(message)
        
        # Confirmamos a RabbitMQ que el trabajo está hecho
        ch.basic_ack(delivery_tag=method.delivery_tag)
        
    except Exception as e:
        print(f"❌ Error procesando mensaje: {e}")
        # Si falla, no hacemos ack (o hacemos nack) para que se reintente luego

def run_processor():
    # 1. Preparar Base de Datos
    time.sleep(5) # Esperar a que la DB arranque
    init_db()

    # 2. Conectar a RabbitMQ
    credentials = pika.PlainCredentials(RABBIT_USER, RABBIT_PASSWORD)
    
    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(
                host=RABBIT_HOST, credentials=credentials, heartbeat=600))
            channel = connection.channel()

            # Aseguramos que el Exchange existe (el mismo que usa Mirroring)
            channel.exchange_declare(exchange=EXCHANGE_NAME, exchange_type='topic', durable=True)

            # Declaramos nuestra COLA personal
            channel.queue_declare(queue=QUEUE_NAME, durable=True)

            # ENLACE (Binding): "Rabbit, mándame a mi cola todo lo que tenga etiqueta 'carp.glucose.*'"
            channel.queue_bind(exchange=EXCHANGE_NAME, queue=QUEUE_NAME, routing_key="carp.glucose.#")

            print("🎧 Esperando datos de glucosa... (Ctrl+C para salir)")
            
            # Empezar a escuchar
            channel.basic_qos(prefetch_count=1) # Procesa de 1 en 1
            channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
            channel.start_consuming()

        except Exception as e:
            print(f"⚠️ Error de conexión RabbitMQ: {e}. Reintentando en 5s...")
            time.sleep(5)

if __name__ == "__main__":
    run_processor()
