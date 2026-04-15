from datetime import timezone

from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.entry.dto.glucose_response import GlucoseResponse


class GlucoseResponseMapper:
    def to_response(self, record: GlucoseRecord) -> GlucoseResponse:
        def _ms(dt):
            if dt is None:
                return None
            return int(dt.replace(tzinfo=timezone.utc).timestamp() * 1000)

        measured_at_ms = (
            int(record.measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000)
            if record.measured_at
            else 0
        )

        return GlucoseResponse(
            id=record.id,
            patient_id=record.patient_id,
            study_id=record.study_id,
            glucose_value=record.glucose_value,
            unit=record.unit,
            measured_at=measured_at_ms,
            measured_at_rounded=_ms(record.measured_at_rounded),
            data_type="glucose_rounded",
        )
