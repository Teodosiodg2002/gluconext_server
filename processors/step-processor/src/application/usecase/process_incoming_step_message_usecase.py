import logging

from application.dto.step_message_dto import StepMessageDto
from application.mapper.step_message_dto_mapper import StepMessageDtoMapper
from application.service.step_service import StepService

logger = logging.getLogger(__name__)


class ProcessIncomingStepMessageUseCase:
    """Persists a step measurement received from messaging."""

    def __init__(self, step_service: StepService) -> None:
        self._step_service = step_service

    def execute(self, message: StepMessageDto) -> None:
        record = StepMessageDtoMapper().to_model(message)
        self._step_service.save_step_data(record)
        logger.debug(
            "Step message processed for patient %s study %s",
            message.patient_id,
            message.study_id,
        )
