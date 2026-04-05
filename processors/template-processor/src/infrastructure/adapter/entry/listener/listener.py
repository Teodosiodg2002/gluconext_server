import logging
import time
from contextlib import contextmanager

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

_RECONNECT_LOG_INTERVAL_SEC = 20.0


@contextmanager
def _suppress_pika_logging():
    root = logging.getLogger("pika")
    prev = root.level
    root.setLevel(logging.CRITICAL)
    try:
        yield
    finally:
        root.setLevel(prev)


def run_processor(service: TemplateMetricService):
    settings = RabbitMQSettings()

    def callback(ch, method, properties, body):
        try:
            message = TemplateMetricMessageDto.model_validate_json(body)
            record = TemplateMetricMessageDtoMapper().to_model(message)
            logger.info("Event received: %s", message.model_dump_json())
            service.save_template_metric_data(record)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as e:
            logger.error("Error processing message: %s", e)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

    credentials = pika.PlainCredentials(settings.rabbit_user, settings.rabbit_password)
    next_reconnect_log_at = 0.0

    while True:
        try:
            with _suppress_pika_logging():
                connection = pika.BlockingConnection(
                    pika.ConnectionParameters(
                        host=settings.rabbit_host,
                        credentials=credentials,
                        heartbeat=600,
                        connection_attempts=1,
                        retry_delay=1,
                        socket_timeout=10,
                    )
                )
                channel = connection.channel()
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
                "RabbitMQ connected (exchange=%s), consuming queue=%s routing_key=%s",
                settings.exchange_name,
                settings.queue_name,
                settings.routing_key_incoming,
            )

            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(
                queue=settings.queue_name, on_message_callback=callback
            )
            channel.start_consuming()

        except Exception as e:
            now = time.monotonic()
            if now >= next_reconnect_log_at:
                logger.warning(
                    "RabbitMQ unavailable (%s). Retrying in 5s…",
                    e,
                )
                next_reconnect_log_at = now + _RECONNECT_LOG_INTERVAL_SEC
            time.sleep(5)
