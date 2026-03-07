from random import random
import time
import json
import pika
import logging

from config.rabbitmq_settings import RabbitMQSettings
settings = RabbitMQSettings()

logger = logging.getLogger(__name__)

def run_processor():
    def callback(ch, method, properties, body):
        try:
            message = json.loads(body)
            logger.info(f"📥 Evento de glucosa procesada recibido: {message}")
            
            desv = random.randint(0, 10)
            up = random.randint(0, 1)

            if up == 1:
                value = message["glucose_value"] + desv
            else:
                value = message["glucose_value"] - desv

            print(value)

            ch.basic_ack(delivery_tag=method.delivery_tag)

        except Exception as e:
            logger.error(f"❌ Error al procesar el evento de glucosa procesada: {e}")

    credentials = pika.PlainCredentials(settings.rabbit_user, settings.rabbit_password)

    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=settings.rabbit_host, credentials=credentials, heartbeat=60))
            channel = connection.channel()
            
            logger.info(f"🔍 Conectado a RabbitMQ en {settings.rabbit_host}")
            channel.exchange_declare(exchange=settings.exchange_name, exchange_type="topic", durable=True)
            channel.queue_declare(queue=settings.queue_name, durable=True)
            channel.queue_bind(queue=settings.queue_name, exchange=settings.exchange_name, routing_key="processed_glucose_rounded")

            logger.info("🎧 Esperando datos de glucosa procesada... (Ctrl+C para salir)")

            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=settings.queue_name, on_message_callback=callback)
            channel.start_consuming()
        except Exception as e:
            logger.error(f"⚠️ Error de conexión RabbitMQ: {e}. Reintentando en 5s...")
            time.sleep(5)