import logging

import pika

from mirroring.infrastructure.adapter.out.config import RabbitMQConfig

logger = logging.getLogger(__name__)

MAX_RETRIES = 5


def connect(
    config: RabbitMQConfig, *, max_retries: int = MAX_RETRIES
) -> tuple[pika.BlockingConnection | None, pika.channel.Channel | None]:
    for attempt in range(max_retries):
        try:
            credentials = pika.PlainCredentials(
                config.rabbit_user, config.rabbit_password
            )
            params = pika.ConnectionParameters(
                host=config.rabbit_host,
                port=config.rabbit_port,
                credentials=credentials,
                heartbeat=600,
                connection_attempts=5,
                retry_delay=10,
            )
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            channel.confirm_delivery()
            channel.exchange_declare(
                exchange=config.exchange_name, exchange_type="topic", durable=True
            )
            logger.info(
                "rabbitmq connected host=%s port=%s",
                config.rabbit_host,
                config.rabbit_port,
            )
            return connection, channel
        except Exception as e:
            logger.warning(
                "rabbitmq attempt %s/%s failed: %s", attempt + 1, max_retries, e
            )

    logger.error("rabbitmq connection failed after %s attempts", max_retries)
    return None, None
