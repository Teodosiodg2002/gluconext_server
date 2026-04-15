from datetime import datetime, timezone

from domain.model.step_record import StepRecord
from application.dto.step_message_dto import StepMessageDto

class StepMessageDtoMapper:
    def to_model(self, message: StepMessageDto) -> StepRecord:
        measured_at = datetime.fromtimestamp(
            message.measured_at / 1000.0, tz=timezone.utc
        ).replace(tzinfo=None)
        return StepRecord(
            patient_id=message.patient_id,
            study_id=message.study_id,
            step_count=message.payload.get("steps"),
            unit=message.payload.get("unit"),
            measured_at=measured_at,
        )
