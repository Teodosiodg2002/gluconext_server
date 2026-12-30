# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
import logging

from application.dto.processed_glucose_message_dto import ProcessedGlucoseMessageDto
from application.service.analytics_service import AnalyticsService

logger = logging.getLogger(__name__)


class ProcessIncomingProcessedGlucoseMessageUseCase:
    """Process a processed-glucose event received from messaging."""

    def __init__(self, analytics_service: AnalyticsService) -> None:
        self._analytics_service = analytics_service

    def execute(self, message: ProcessedGlucoseMessageDto) -> None:
        self.execute_batch([message])

    def execute_batch(self, messages: list[ProcessedGlucoseMessageDto]) -> None:
        if not messages:
            return
        self._analytics_service.predict_values_batch(messages)
        logger.debug(
            "Processed glucose batch handled (%s messages)",
            len(messages),
        )
