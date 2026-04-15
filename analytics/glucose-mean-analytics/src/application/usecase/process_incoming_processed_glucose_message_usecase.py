import logging

from application.dto.processed_glucose_message_dto import ProcessedGlucoseMessageDto
from application.service.analytics_service import AnalyticsService

logger = logging.getLogger(__name__)


class ProcessIncomingProcessedGlucoseMessageUseCase:
    """Process a processed-glucose event received from messaging."""

    def __init__(self, analytics_service: AnalyticsService) -> None:
        self._analytics_service = analytics_service

    def execute(self, message: ProcessedGlucoseMessageDto) -> None:
        self._analytics_service.predict_value(message)
        logger.debug(
            "Processed glucose message handled for patient %s study %s",
            message.patient_id,
            message.study_id,
        )
