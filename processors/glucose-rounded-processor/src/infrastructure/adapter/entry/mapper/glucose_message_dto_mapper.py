from datetime import datetime, timezone

from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.entry.dto.glucose_message_dto import GlucoseMessageDto


class GlucoseMessageDtoMapper:
    def to_model(self, message: GlucoseMessageDto) -> GlucoseRecord:
        measured_at = datetime.fromtimestamp(
            message.timestamp / 1000.0, tz=timezone.utc
        ).replace(tzinfo=None)
        return GlucoseRecord(
            patient_id=message.patient_id,
            study_id=message.study_id,
            glucose_value=message.glucose_mg_dl,
            measured_at=measured_at,
        )