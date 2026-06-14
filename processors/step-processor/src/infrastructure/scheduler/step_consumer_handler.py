import logging
from typing import Any

from pydantic import ValidationError

from application.dto.step_message_dto import StepMessageDto
from application.usecase.process_incoming_step_message_usecase import (
    ProcessIncomingStepMessageUseCase,
)
from domain.exceptions import StepStoreUnavailable

logger = logging.getLogger(__name__)


class StepConsumerHandler:
    """Procesa un mensaje RabbitMQ: validación, caso de uso y ack/nack."""

    def __init__(self, use_case: ProcessIncomingStepMessageUseCase) -> None:
        self._use_case = use_case

    def handle_message(
        self,
        ch: Any,
        method: Any,
        properties: Any,
        body: bytes,
    ) -> None:
        try:
            message = StepMessageDto.model_validate_json(body)
            logger.info(
                "Step event received at %s for patient %s and study %s",
                message.measured_at,
                message.patient_id,
                message.study_id,
            )
            self._use_case.execute(message)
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
