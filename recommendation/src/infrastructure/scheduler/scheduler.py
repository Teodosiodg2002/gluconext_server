import logging
import time

import pika

from application.service.recommendation_service import RecommendationService
from application.usecase.process_incoming_recommendation_message_usecase import (
    ProcessIncomingRecommendationMessageUseCase,
)
from domain.exceptions import MessagingUnavailable
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit.rabbit_connection import (
    connect_recommendation_consumer,
)
from infrastructure.scheduler.recommendation_consumer_handler import (
    RecommendationConsumerHandler,
)

logger = logging.getLogger(__name__)

SLEEP_TIME = 5


def run_recommendation_scheduler(service: RecommendationService) -> None:
    """Bucle principal del consumidor RabbitMQ para recommendation."""
    config = RabbitMQConfig()
    handler = RecommendationConsumerHandler(
        ProcessIncomingRecommendationMessageUseCase(service)
    )

    logger.info("Starting recommendation scheduler")

    while True:
        connection: pika.BlockingConnection | None = None
        try:
            connection, channel = connect_recommendation_consumer(config)
            channel.basic_consume(
                queue=config.queue_name,
                on_message_callback=handler.handle_message,
            )
            channel.start_consuming()
        except MessagingUnavailable as exception:
            logger.warning("RabbitMQ: %s", exception)
            time.sleep(SLEEP_TIME)
        except pika.exceptions.AMQPError as exception:
            logger.warning("RabbitMQ (AMQP): %s", exception)
            time.sleep(SLEEP_TIME)
        except Exception:
            logger.exception("unexpected error in recommendation scheduler loop;")
            raise
        finally:
            if connection and connection.is_open:
                try:
                    connection.close()
                except Exception:
                    pass
