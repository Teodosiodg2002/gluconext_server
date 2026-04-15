import logging

from application.dto.recommendation_message_dto import RecommendationMessageDto
from application.service.recommendation_service import RecommendationService

logger = logging.getLogger(__name__)


class ProcessIncomingRecommendationMessageUseCase:
    """Process an analytics event received from messaging."""

    def __init__(self, recommendation_service: RecommendationService) -> None:
        self._recommendation_service = recommendation_service

    def execute(self, message: RecommendationMessageDto) -> None:
        self._recommendation_service.process_analytic(message)
        logger.debug(
            "Analytics message processed for recommendation. patient=%s study=%s",
            message.patient_id,
            message.study_id,
        )
