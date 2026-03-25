import logging
import time

import pika

from application.service.step_service import StepService
from infrastructure.adapter.config.rabbitmq_config import RabbitMQSettings
from infrastructure.adapter.entry.dto.step_message_dto import StepMessageDto
from infrastructure.adapter.entry.mapper.step_message_dto_mapper import (
    StepMessageDtoMapper,
)

logger = logging.getLogger(__name__)


def run_processor(service: StepService):
    settings = RabbitMQSettings()

    def callback(ch, method, properties, body):
        try:
            message = StepMessageDto.model_validate_json(body)
            record = StepMessageDtoMapper().to_model(message)
            logger.info("Evento de pasos recibido: %s", message.model_dump_json())
            service.save_step_data(record)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            logger.error("Error procesando mensaje: %s", e)

    credentials = pika.PlainCredentials(settings.rabbit_user, settings.rabbit_password)

    while True:
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=settings.rabbit_host,
                    credentials=credentials,
                    heartbeat=600,
                )
            )
            channel = connection.channel()

            logger.info("RabbitMQ conectado (exchange=%s)", settings.exchange_name)
            channel.exchange_declare(
                exchange=settings.exchange_name,
                exchange_type="topic",
                durable=True,
            )
            channel.queue_declare(queue=settings.queue_name, durable=True)
            channel.queue_bind(
                exchange=settings.exchange_name,
                queue=settings.queue_name,
                routing_key=settings.routing_key_incoming,
            )

            logger.info(
                "Consumiendo cola=%s routing_key=%s",
                settings.queue_name,
                settings.routing_key_incoming,
            )

            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(
                queue=settings.queue_name, on_message_callback=callback
            )
            channel.start_consuming()

        except Exception as e:
            logger.error("Error de conexión RabbitMQ: %s. Reintentando en 5s...", e)
            time.sleep(5)
