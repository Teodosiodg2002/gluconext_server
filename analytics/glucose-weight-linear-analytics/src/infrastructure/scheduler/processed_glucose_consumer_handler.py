import logging
from typing import Any

from pydantic import ValidationError

from application.dto.processed_glucose_message_dto import ProcessedGlucoseMessageDto
from application.usecase.process_incoming_processed_glucose_message_usecase import (
    ProcessIncomingProcessedGlucoseMessageUseCase,
)
from domain.exceptions import AnalyticsStoreUnavailable

logger = logging.getLogger(__name__)


class ProcessedGlucoseConsumerHandler:
    """Procesa un mensaje RabbitMQ: validación, caso de uso y ack/nack."""

    def __init__(
        self, use_case: ProcessIncomingProcessedGlucoseMessageUseCase
    ) -> None:
        self._use_case = use_case

    def handle_message(
        self,
        ch: Any,
        method: Any,
        properties: Any,
        body: bytes,
    ) -> None:
        try:
            message = ProcessedGlucoseMessageDto.model_validate_json(body)
            logger.info(
                "Processed glucose event received for patient %s and study %s",
                message.patient_id,
                message.study_id,
            )
            self._use_case.execute(message)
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
