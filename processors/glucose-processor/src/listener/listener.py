import datetime
import time
import json
import pika

from config.rabbitmq_settings import RabbitMQSettings
from repository.glucose_repository import GlucoseRepository
from domain.glucose import GlucoseRecord
from services.glucose_service import GlucoseService

repository = GlucoseRepository()
service = GlucoseService(repository=GlucoseRepository())

def _message_to_record(data: dict) -> GlucoseRecord:
    if 'patient_id' not in data or 'study_id' not in data or 'glucose_mg_dl' not in data or 'timestamp' not in data:
        raise ValueError("Datos incompletos")

    return GlucoseRecord(
        patient_id=data.get('patient_id'),
        study_id=data.get('study_id'),
        glucose_value=data.get('glucose_mg_dl'),
        measured_at=datetime.datetime.fromtimestamp(data.get('timestamp') / 1000)
    )

def callback(ch, method, properties, body):
    try:
        message = json.loads(body)
        print(f"📥 Evento de glucosa recibido: {message}")
        record = _message_to_record(message)
        service.save_glucose_data(record)

        ch.basic_ack(delivery_tag=method.delivery_tag)
        
    except Exception as e:
        print(f"❌ Error procesando mensaje: {e}")

def run_processor():
    credentials = pika.PlainCredentials(RabbitMQSettings().rabbit_user, RabbitMQSettings().rabbit_password)
    
    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(
                host=RabbitMQSettings().rabbit_host, credentials=credentials, heartbeat=600))
            
            channel = connection.channel()
            channel.exchange_declare(exchange=RabbitMQSettings().exchange_name, exchange_type='topic', durable=True)
            channel.queue_declare(queue=RabbitMQSettings().queue_name, durable=True)
            channel.queue_bind(exchange=RabbitMQSettings().exchange_name, queue=RabbitMQSettings().queue_name, routing_key="carp.glucose.#")

            print("🎧 Esperando datos de glucosa... (Ctrl+C para salir)")
            
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=RabbitMQSettings().queue_name, on_message_callback=callback)
            channel.start_consuming()

        except Exception as e:
            print(f"⚠️ Error de conexión RabbitMQ: {e}. Reintentando en 5s...")
            time.sleep(5)


