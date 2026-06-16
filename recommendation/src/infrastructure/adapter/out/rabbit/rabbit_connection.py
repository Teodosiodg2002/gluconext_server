import logging

import pika

from domain.exceptions.messaging_unavailable import MessagingUnavailable
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.scheduler.batch_consumer_config import BatchConsumerConfig

logger = logging.getLogger(__name__)


def connect_recommendation_consumer(
    config: RabbitMQConfig,
) -> tuple[pika.BlockingConnection, pika.channel.Channel]:
    """Open a connection and channel to consume the recommendation queue."""
    try:
        credentials = pika.PlainCredentials(
            config.rabbit_user,
            config.rabbit_password,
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
            "RabbitMQ: failed to connect recommendation consumer"
        ) from exc
