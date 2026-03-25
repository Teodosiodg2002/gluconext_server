import logging
import time

import pika

from application.service.template_metric_service import TemplateMetricService
from infrastructure.adapter.config.rabbitmq_config import RabbitMQSettings
from infrastructure.adapter.entry.dto.template_metric_message_dto import (
    TemplateMetricMessageDto,
)
from infrastructure.adapter.entry.mapper.template_metric_message_dto_mapper import (
    TemplateMetricMessageDtoMapper,
)

logger = logging.getLogger(__name__)


def run_processor(service: TemplateMetricService):
    settings = RabbitMQSettings()

    def callback(ch, method, properties, body):
        try:
            message = TemplateMetricMessageDto.model_validate_json(body)
            record = TemplateMetricMessageDtoMapper().to_model(message)
            logger.info("Evento recibido: %s", message.model_dump_json())
            service.save_template_metric_data(record)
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

            logger.info(
                "RabbitMQ conectado (exchange=%s)", settings.incoming_exchange
            )
            channel.exchange_declare(
                exchange=settings.incoming_exchange,
                exchange_type="topic",
                durable=True,
            )
            channel.queue_declare(queue=settings.queue_name, durable=True)
            channel.queue_bind(
                exchange=settings.incoming_exchange,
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
