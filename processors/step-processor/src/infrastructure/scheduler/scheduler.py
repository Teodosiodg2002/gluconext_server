import logging
import time

import pika
from pydantic import ValidationError

from application.dto.step_message_dto import StepMessageDto
from application.service.step_service import StepService
from application.usecase.process_incoming_step_message_usecase import (
    ProcessIncomingStepMessageUseCase,
)
from domain.exceptions import MessagingUnavailable, StepStoreUnavailable
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit.rabbit_connection import connect_step_consumer

logger = logging.getLogger(__name__)

SLEEP_TIME = 5


def run_step_scheduler(service: StepService) -> None:
    """
    Main RabbitMQ consumer loop for steps.
    """
    config = RabbitMQConfig()
    process_incoming_step_message_use_case = ProcessIncomingStepMessageUseCase(service)

    def callback(ch, method, properties, body):
        try:
            message = StepMessageDto.model_validate_json(body)
            logger.info(
                "Step event received at %s for patient %s and study %s",
                message.measured_at,
                message.patient_id,
                message.study_id,
            )
            process_incoming_step_message_use_case.execute(message)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except ValidationError as exception:
            logger.error("Step message invalid: %s", exception)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        except StepStoreUnavailable as exception:
            logger.error("SQLAlchemy (step): %s", exception)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        except Exception:
            logger.exception(
                "unexpected error processing message; nack without requeue"
            )
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

    logger.info("Starting step processor scheduler")

    while True:
        connection: pika.BlockingConnection | None = None
        try:
            connection, channel = connect_step_consumer(config)
            channel.basic_consume(
                queue=config.queue_name, on_message_callback=callback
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
