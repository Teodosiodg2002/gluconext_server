from datetime import datetime, timezone

from domain.model.step_record import StepRecord
from infrastructure.adapter.entry.dto.step_message_dto import StepMessageDto


class StepMessageDtoMapper:
    def to_model(self, message: StepMessageDto) -> StepRecord:
        return StepRecord(
            patient_id=message.patient_id,
            study_id=message.study_id,
            step_count=message.step_count,
            measured_at=datetime.fromtimestamp(
                message.timestamp / 1000.0, tz=timezone.utc
            ).replace(tzinfo=None),
        )
