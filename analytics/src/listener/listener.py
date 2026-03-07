import datatime
import time
import json
import pika

from config.rabbitmq_settings import RabbitMQSettings
from repository.analytics_repository import AnalyticsRepository
from service.analytics_service import AnalyticsService

repository = AnalyticsRepository()
service = AnalyticsService(repository)

def callback(ch, method, properties, body):
    try:
        message = json.loads(body)
        print(f"📥 Evento de glucosa procesada recibido: {message}")
        
        # TODO: Implementar el procesamiento de los datos
        
        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        print(f"❌ Error al procesar el evento de glucosa procesada: {e}")
    finally:
        ch.basic_ack(delivery_tag=method.delivery_tag)

def run_processor():
    settings = RabbitMQSettings()
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=settings.rabbit_host))
    channel = connection.channel()
    channel.queue_declare(queue=settings.queue_name)