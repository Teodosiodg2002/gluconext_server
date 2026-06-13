import logging
from typing import Any

from pydantic import ValidationError

from application.dto.glucose_message_dto import GlucoseMessageDto
from application.usecase.process_incoming_glucose_message_usecase import (
    ProcessIncomingGlucoseMessageUseCase,
)
from domain.exceptions import GlucoseRoundedStoreUnavailable

logger = logging.getLogger(__name__)


class GlucoseRoundedConsumerHandler:
    """Procesa un mensaje RabbitMQ: validación, caso de uso y ack/nack."""

    def __init__(self, use_case: ProcessIncomingGlucoseMessageUseCase) -> None:
        self._use_case = use_case

    def handle_message(
        self,
        ch: Any,
        method: Any,
        properties: Any,
        body: bytes,
    ) -> None:
        try:
            message = GlucoseMessageDto.model_validate_json(body)
            logger.info(
                "Glucose event received at %s for patient %s and study %s",
                message.measured_at,
                message.patient_id,
                message.study_id,
            )
            self._use_case.execute(message)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except ValidationError as exception:
            logger.error("Glucose message invalid: %s", exception)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        except GlucoseRoundedStoreUnavailable as exception:
            logger.error("SQLAlchemy (glucose rounded): %s", exception)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        except Exception:
            logger.exception(
                "unexpected error processing rounded glucose message; nack without requeue"
            )
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
