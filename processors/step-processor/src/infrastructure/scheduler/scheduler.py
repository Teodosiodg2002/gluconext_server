import logging
import time

import pika

from application.service.step_service import StepService
from application.usecase.process_incoming_step_message_usecase import (
    ProcessIncomingStepMessageUseCase,
)
from domain.exceptions import MessagingUnavailable
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit.rabbit_connection import connect_step_consumer
from infrastructure.scheduler.step_consumer_handler import StepConsumerHandler

logger = logging.getLogger(__name__)

SLEEP_TIME = 5


def run_step_scheduler(service: StepService) -> None:
    """Bucle principal del consumidor RabbitMQ para steps."""
    config = RabbitMQConfig()
    handler = StepConsumerHandler(ProcessIncomingStepMessageUseCase(service))

    logger.info("Starting step processor scheduler")

    while True:
        connection: pika.BlockingConnection | None = None
        try:
            connection, channel = connect_step_consumer(config)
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
                "unexpected error in scheduler loop;",
            )
            raise
        finally:
            if connection and connection.is_open:
                try:
                    connection.close()
                except Exception:
                    pass
