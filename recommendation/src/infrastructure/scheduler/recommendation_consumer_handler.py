import logging
from typing import Any

from pydantic import ValidationError

from application.dto.recommendation_message_dto import RecommendationMessageDto
from application.usecase.process_incoming_recommendation_message_usecase import (
    ProcessIncomingRecommendationMessageUseCase,
)
from domain.exceptions import RecommendationStoreUnavailable

logger = logging.getLogger(__name__)


class RecommendationConsumerHandler:
    """Procesa un mensaje RabbitMQ: validación, caso de uso y ack/nack."""

    def __init__(
        self, use_case: ProcessIncomingRecommendationMessageUseCase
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
            message = RecommendationMessageDto.model_validate_json(body)
            logger.info(
                "Analytics message received for recommendation patient=%s study=%s",
                message.patient_id,
                message.study_id,
            )
            self._use_case.execute(message)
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
