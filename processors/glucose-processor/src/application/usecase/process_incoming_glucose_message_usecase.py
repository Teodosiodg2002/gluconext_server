import logging

from application.dto.glucose_message_dto import GlucoseMessageDto
from application.mapper.glucose_message_dto_mapper import GlucoseMessageDtoMapper
from application.service.glucose_service import GlucoseService

logger = logging.getLogger(__name__)


class ProcessIncomingGlucoseMessageUseCase:
    """Persist and publish a glucose measurement received from messaging."""

    def __init__(
        self,
        glucose_service: GlucoseService
    ) -> None:
        self._glucose_service = glucose_service

    def execute(self, message: GlucoseMessageDto) -> None:
        record = GlucoseMessageDtoMapper().to_model(message)
        self._glucose_service.save_glucose_data(record)
        logger.debug(
            "Glucose message processed for patient %s study %s",
            message.patient_id,
            message.study_id,
        )
