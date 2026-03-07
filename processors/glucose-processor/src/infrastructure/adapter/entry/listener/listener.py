import logging
import time
import pika

from application.service.glucose_service import GlucoseService
from infrastructure.adapter.config.rabbitmq_config import RabbitMQSettings
from infrastructure.adapter.entry.dto.glucose_message_dto import GlucoseMessageDto
from infrastructure.adapter.entry.mapper.glucose_message_dto_mapper import GlucoseMessageDtoMapper

logger = logging.getLogger(__name__)


def run_processor(service: GlucoseService):
    def callback(ch, method, properties, body):
        try:
            message = GlucoseMessageDto.model_validate_json(body)
            record = GlucoseMessageDtoMapper().to_model(message)
            logger.info(f"📥 Evento de glucosa recibido: {message.model_dump_json()}")
            service.save_glucose_data(record)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            logger.error(f"❌ Error procesando mensaje: {e}")

    credentials = pika.PlainCredentials(
        RabbitMQSettings().rabbit_user, RabbitMQSettings().rabbit_password
    )

    while True:
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=RabbitMQSettings().rabbit_host,
                    credentials=credentials,
                    heartbeat=600,
                )
            )
            channel = connection.channel()

            logger.info("🔍 Conexión a RabbitMQ establecida correctamente")
            channel.exchange_declare(
                exchange=RabbitMQSettings().exchange_glucose_name,
                exchange_type="topic",
                durable=True,
            )
            channel.queue_declare(queue=RabbitMQSettings().queue_name, durable=True)
            channel.queue_bind(
                exchange=RabbitMQSettings().exchange_glucose_name,
                queue=RabbitMQSettings().queue_name,
                routing_key="carp_glucose",
            )

            logger.info("🎧 Esperando datos de glucosa... (Ctrl+C para salir)")

            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(
                queue=RabbitMQSettings().queue_name, on_message_callback=callback
            )
            channel.start_consuming()

        except Exception as e:
            logger.error(f"⚠️ Error de conexión RabbitMQ: {e}. Reintentando en 5s...")
            time.sleep(5)
