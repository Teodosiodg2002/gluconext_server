import logging

from application.dto.recommendation_message_dto import RecommendationMessageDto
from application.service.recommendation_service import RecommendationService

logger = logging.getLogger(__name__)


class ProcessIncomingRecommendationMessageUseCase:
    """Process an analytics event received from messaging."""

    def __init__(self, recommendation_service: RecommendationService) -> None:
        self._recommendation_service = recommendation_service

    def execute(self, message: RecommendationMessageDto) -> None:
        self.execute_batch([message])

    def execute_batch(self, messages: list[RecommendationMessageDto]) -> None:
        if not messages:
            return
        self._recommendation_service.process_analytics_batch(messages)
        logger.debug(
            "Analytics batch processed for recommendation (%s messages)",
            len(messages),
        )
