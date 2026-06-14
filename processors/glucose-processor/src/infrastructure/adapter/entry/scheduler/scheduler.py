import logging
import time

import pika

from application.service.glucose_service import GlucoseService
from application.usecase.process_incoming_glucose_message_usecase import (
    ProcessIncomingGlucoseMessageUseCase,
)
from domain.exceptions import MessagingUnavailable
from infrastructure.adapter.entry.scheduler.glucose_consumer_handler import (
    GlucoseConsumerHandler,
)
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit.rabbit_connection import connect_glucose_consumer

logger = logging.getLogger(__name__)

SLEEP_TIME = 5


def run_glucose_scheduler(service: GlucoseService) -> None:
    """Bucle principal del consumidor RabbitMQ."""
    config = RabbitMQConfig()
    handler = GlucoseConsumerHandler(ProcessIncomingGlucoseMessageUseCase(service))

    logger.info("Starting glucose processor scheduler")

    while True:
        connection: pika.BlockingConnection | None = None
        try:
            connection, channel = connect_glucose_consumer(config)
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
                "unexpected error in scheduler loop;"
            )
            raise
        finally:
            if connection and connection.is_open:
                try:
                    connection.close()
                except Exception:
                    pass
