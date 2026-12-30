# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics; solo cambian los nombres.
import logging
import time

import pika

from application.service.analytics_service import AnalyticsService
from application.usecase.process_incoming_processed_glucose_message_usecase import (
    ProcessIncomingProcessedGlucoseMessageUseCase,
)
from domain.exceptions import MessagingUnavailable
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit.rabbit_connection import connect_analytics_consumer
from infrastructure.scheduler.processed_glucose_consumer_handler import (
    ProcessedGlucoseConsumerHandler,
)

logger = logging.getLogger(__name__)

SLEEP_TIME = 5


def run_analytics_scheduler(service: AnalyticsService) -> None:
    """Bucle principal del consumidor RabbitMQ para analytics glucose-model."""
    config = RabbitMQConfig()
    handler = ProcessedGlucoseConsumerHandler(
        ProcessIncomingProcessedGlucoseMessageUseCase(service)
    )

    logger.info("Starting analytics glucose-model scheduler")

    while True:
        connection: pika.BlockingConnection | None = None
        try:
            connection, channel = connect_analytics_consumer(config)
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
            logger.exception(
                "unexpected error in analytics glucose-model scheduler loop;"
            )
            raise
        finally:
            if connection and connection.is_open:
                try:
                    connection.close()
                except Exception:
                    pass
