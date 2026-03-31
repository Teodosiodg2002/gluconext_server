import datetime
import time
import json
import pika
import logging

from application.service.analytics_service import AnalyticsService
from infrastructure.adapter.config.rabbitmq_settings import RabbitMQSettings
settings = RabbitMQSettings()

logger = logging.getLogger(__name__)


def process_message(body: bytes, analytics_service: AnalyticsService):
    message = json.loads(body)
    now_utc = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    two_hours_ago = now_utc - datetime.timedelta(hours=2)
    return analytics_service.predict_value(
        message["study_id"],
        message["patient_id"],
        two_hours_ago,
        now_utc,
    )


def run_processor(analytics_service: AnalyticsService):
    def callback(ch, method, properties, body):
        try:
            logger.info(f"📥 Evento de glucosa procesada recibido: {body.decode()}")
            record = process_message(body, analytics_service)
            logger.info(f"🔍 Valor predicho: {record}")

            ch.basic_ack(delivery_tag=method.delivery_tag)

        except Exception as e:
            logger.error(f"❌ Error al procesar el evento de glucosa procesada: {e}")

    credentials = pika.PlainCredentials(settings.rabbit_user, settings.rabbit_password)

    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=settings.rabbit_host, credentials=credentials, heartbeat=600))
            channel = connection.channel()
            
            logger.info(f"🔍 Conectado a RabbitMQ en {settings.rabbit_host}")
            channel.exchange_declare(exchange=settings.exchange_name, exchange_type="topic", durable=True)
            channel.queue_declare(queue=settings.queue_name, durable=True)
            channel.queue_bind(queue=settings.queue_name, exchange=settings.exchange_name, routing_key=settings.routing_key_incoming)

            logger.info("🎧 Esperando datos de glucosa procesada... (Ctrl+C para salir)")

            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=settings.queue_name, on_message_callback=callback)
            channel.start_consuming()
        except Exception as e:
            logger.error(f"⚠️ Error de conexión RabbitMQ: {e}. Reintentando en 5s...")
            time.sleep(5)