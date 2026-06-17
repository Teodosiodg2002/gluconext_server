import logging

import pika

from domain.exceptions.messaging_unavailable import MessagingUnavailable
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.entry.scheduler.batch_consumer_config import (
    BatchConsumerConfig,
)

logger = logging.getLogger(__name__)

MAX_RETRIES = 5


def connect_glucose_consumer(
    config: RabbitMQConfig,
) -> tuple[pika.BlockingConnection, pika.channel.Channel]:
    """
    Open a connection and channel to consume the glucose queue (queue + binding).
    """
    try:
        credentials = pika.PlainCredentials(
            config.rabbit_user, config.rabbit_password
        )
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host=config.rabbit_host,
                port=config.rabbit_port,
                credentials=credentials,
                heartbeat=600,
                connection_attempts=1,
                retry_delay=1,
                socket_timeout=10,
            )
        )
        channel = connection.channel()
        channel.exchange_declare(
            exchange=config.exchange_name,
            exchange_type="topic",
            durable=True,
        )
        channel.queue_declare(queue=config.queue_name, durable=True)
        channel.queue_bind(
            exchange=config.exchange_name,
            queue=config.queue_name,
            routing_key=config.routing_key_incoming,
        )
        channel.basic_qos(prefetch_count=BatchConsumerConfig().prefetch_count)
        logger.info(
            "rabbitmq consumer connected host=%s queue=%s routing_key=%s",
            config.rabbit_host,
            config.queue_name,
            config.routing_key_incoming,
        )
        return connection, channel
    except (
        pika.exceptions.AMQPConnectionError,
        pika.exceptions.AMQPChannelError,
        ConnectionResetError,
        OSError,
    ) as exc:
        raise MessagingUnavailable(
            "RabbitMQ: failed to connect glucose consumer"
        ) from exc


def connect_processed_glucose_publisher(
    config: RabbitMQConfig,
    *,
    max_retries: int = MAX_RETRIES,
) -> tuple[pika.BlockingConnection | None, pika.channel.Channel | None]:
    """
    Open a connection and channel to publish processed glucose events (topic exchange).
    """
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
                exchange=config.exchange_name,
                exchange_type="topic",
                durable=True,
            )
            logger.info(
                "rabbitmq publisher connected host=%s port=%s",
                config.rabbit_host,
                config.rabbit_port,
            )
            return connection, channel
        except Exception as e:
            logger.warning(
                "rabbitmq publisher attempt %s/%s failed: %s",
                attempt + 1,
                max_retries,
                e,
            )

    logger.error(
        "rabbitmq publisher connection failed after %s attempts", max_retries
    )
    return None, None
