from datetime import datetime, timezone

from domain.model.glucose_record import GlucoseRecord
from application.dto.glucose_message_dto import GlucoseMessageDto


class GlucoseMessageDtoMapper:
    def to_model(self, message: GlucoseMessageDto) -> GlucoseRecord:
        measured_at = datetime.fromtimestamp(
            message.measured_at / 1000_000.0, tz=timezone.utc
        ).replace(tzinfo=None)
        return GlucoseRecord(
            patient_id=message.patient_id,
            study_id=message.study_id,
            glucose_value=message.payload.get("value"),
            unit=message.payload.get("unit"),
            measured_at=measured_at,
        )