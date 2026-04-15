import logging
import time

import pika
from pydantic import ValidationError

from application.dto.recommendation_message_dto import RecommendationMessageDto
from application.service.recommendation_service import RecommendationService
from application.usecase.process_incoming_recommendation_message_usecase import (
    ProcessIncomingRecommendationMessageUseCase,
)
from domain.exceptions import MessagingUnavailable, RecommendationStoreUnavailable
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit.rabbit_connection import (
    connect_recommendation_consumer,
)

logger = logging.getLogger(__name__)

SLEEP_TIME = 5


def run_recommendation_scheduler(service: RecommendationService) -> None:
    """Bucle principal del consumidor RabbitMQ para recommendation."""
    config = RabbitMQConfig()
    process_incoming_recommendation_message_use_case = (
        ProcessIncomingRecommendationMessageUseCase(service)
    )

    def callback(ch, method, properties, body):
        try:
            message = RecommendationMessageDto.model_validate_json(body)
            logger.info(
                "Analytics message received for recommendation patient=%s study=%s",
                message.patient_id,
                message.study_id,
            )
            process_incoming_recommendation_message_use_case.execute(message)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except ValidationError as exception:
            logger.error("Recommendation message invalid: %s", exception)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        except RecommendationStoreUnavailable as exception:
            logger.error("SQLAlchemy (recommendation): %s", exception)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        except Exception:
            logger.exception(
                "unexpected error processing recommendation message; nack without requeue"
            )
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

    logger.info("Starting recommendation scheduler")

    while True:
        connection: pika.BlockingConnection | None = None
        try:
            connection, channel = connect_recommendation_consumer(config)
            channel.basic_consume(queue=config.queue_name, on_message_callback=callback)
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
