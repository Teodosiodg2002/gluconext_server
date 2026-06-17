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
        self.execute_batch([message])

    def execute_batch(self, messages: list[StepMessageDto]) -> None:
        if not messages:
            return
        mapper = StepMessageDtoMapper()
        records = [mapper.to_model(message) for message in messages]
        self._step_service.save_step_data_batch(records)
        logger.debug("Step batch processed (%s messages)", len(messages))
