import logging
import time

import pika
from pydantic import ValidationError

from application.dto.glucose_message_dto import GlucoseMessageDto
from application.mapper.glucose_message_dto_mapper import GlucoseMessageDtoMapper
from application.usecase.process_incoming_glucose_message_usecase import (
    ProcessIncomingGlucoseMessageUseCase,
)
from domain.exceptions import GlucoseStoreUnavailable, MessagingUnavailable
from application.service.glucose_service import GlucoseService
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit.rabbit_connection import connect_glucose_consumer

logger = logging.getLogger(__name__)

SLEEP_TIME = 5


def run_glucose_scheduler(service: GlucoseService) -> None:
    """
    Bucle principal del consumidor RabbitMQ (equivalente a run_mirroring en carp-mirroring).
    """
    config = RabbitMQConfig()
    process_incoming_glucose_message_use_case = ProcessIncomingGlucoseMessageUseCase(service)

    def callback(ch, method, properties, body):
        try:
            message = GlucoseMessageDto.model_validate_json(body)
            logger.info(
                "Glucose event received at %s for patient %s and study %s",
                message.measured_at,
                message.patient_id,
                message.study_id,
            )
            process_incoming_glucose_message_use_case.execute(message)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except ValidationError as exception:
            logger.error("Glucose message invalid: %s", exception)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        except GlucoseStoreUnavailable as exception:
            logger.error("SQLAlchemy (glucose): %s", exception)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        except Exception:
            logger.exception(
                "unexpected error processing message; nack without requeue"
            )
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

    logger.info("Starting glucose processor scheduler")

    while True:
        connection: pika.BlockingConnection | None = None
        try:
            connection, channel = connect_glucose_consumer(config)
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
                "unexpected error in scheduler loop;"
            )
            raise
        finally:
            if connection and connection.is_open:
                try:
                    connection.close()
                except Exception:
                    pass
