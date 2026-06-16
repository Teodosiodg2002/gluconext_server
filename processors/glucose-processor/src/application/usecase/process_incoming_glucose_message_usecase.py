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
        self.execute_batch([message])

    def execute_batch(self, messages: list[GlucoseMessageDto]) -> None:
        if not messages:
            return
        mapper = GlucoseMessageDtoMapper()
        records = [mapper.to_model(message) for message in messages]
        self._glucose_service.save_glucose_data_batch(records)
        logger.debug("Glucose batch processed (%s messages)", len(messages))
