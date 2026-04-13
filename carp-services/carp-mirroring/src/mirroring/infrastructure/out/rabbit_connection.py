import logging

import pika

from mirroring.infrastructure.out.config import RabbitMQSettings

logger = logging.getLogger(__name__)

RABBIT_AMQP_PORT = 5672
MAX_RETRIES = 5


def connect(
    settings: RabbitMQSettings, *, max_retries: int = MAX_RETRIES
) -> tuple[pika.BlockingConnection | None, pika.channel.Channel | None]:
    for attempt in range(max_retries):
        try:
            credentials = pika.PlainCredentials(
                settings.rabbit_user, settings.rabbit_password
            )
            params = pika.ConnectionParameters(
                host=settings.rabbit_host,
                port=RABBIT_AMQP_PORT,
                credentials=credentials,
                heartbeat=600,
                connection_attempts=5,
                retry_delay=10,
            )
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            channel.confirm_delivery()
            channel.exchange_declare(
                exchange=settings.exchange_name, exchange_type="topic", durable=True
            )
            logger.info("rabbitmq connected host=%s", settings.rabbit_host)
            return connection, channel
        except Exception as e:
            logger.warning(
                "rabbitmq attempt %s/%s failed: %s", attempt + 1, max_retries, e
            )

    logger.error("rabbitmq connection failed after %s attempts", max_retries)
    return None, None
