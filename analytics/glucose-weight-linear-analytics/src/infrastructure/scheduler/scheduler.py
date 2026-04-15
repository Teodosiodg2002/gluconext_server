import logging
import time

import pika
from pydantic import ValidationError

from application.dto.processed_glucose_message_dto import ProcessedGlucoseMessageDto
from application.service.analytics_service import AnalyticsService
from application.usecase.process_incoming_processed_glucose_message_usecase import (
    ProcessIncomingProcessedGlucoseMessageUseCase,
)
from domain.exceptions import AnalyticsStoreUnavailable, MessagingUnavailable
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit.rabbit_connection import connect_analytics_consumer

logger = logging.getLogger(__name__)

SLEEP_TIME = 5


def run_analytics_scheduler(service: AnalyticsService) -> None:
    """Bucle principal del consumidor RabbitMQ para analytics weight-linear."""
    config = RabbitMQConfig()
    process_incoming_processed_glucose_message_use_case = (
        ProcessIncomingProcessedGlucoseMessageUseCase(service)
    )

    def callback(ch, method, properties, body):
        try:
            message = ProcessedGlucoseMessageDto.model_validate_json(body)
            logger.info(
                "Processed glucose event received for patient %s and study %s",
                message.patient_id,
                message.study_id,
            )
            process_incoming_processed_glucose_message_use_case.execute(message)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except ValidationError as exception:
            logger.error("Processed glucose message invalid: %s", exception)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        except AnalyticsStoreUnavailable as exception:
            logger.error("SQLAlchemy (analytics weight-linear): %s", exception)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        except Exception:
            logger.exception(
                "unexpected error processing analytics weight-linear message; nack without requeue"
            )
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

    logger.info("Starting analytics weight-linear scheduler")

    while True:
        connection: pika.BlockingConnection | None = None
        try:
            connection, channel = connect_analytics_consumer(config)
            channel.basic_consume(queue=config.queue_name, on_message_callback=callback)
            channel.start_consuming()
        except MessagingUnavailable as exception:
            logger.warning("RabbitMQ: %s", exception)
            time.sleep(SLEEP_TIME)
        except pika.exceptions.AMQPError as exception:
            logger.warning("RabbitMQ (AMQP): %s", exception)
            time.sleep(SLEEP_TIME)
        except Exception:
            logger.exception("unexpected error in analytics weight-linear scheduler loop;")
            raise
        finally:
            if connection and connection.is_open:
                try:
                    connection.close()
                except Exception:
                    pass
