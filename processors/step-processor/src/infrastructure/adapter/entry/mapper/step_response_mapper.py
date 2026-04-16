from datetime import timezone

from domain.model.step_record import StepRecord
from infrastructure.adapter.entry.dto.step_response import StepResponse


class StepResponseMapper:
    def to_response(self, record: StepRecord) -> StepResponse:
        def _ms(dt):
            if dt is None:
                return None
            return int(dt.replace(tzinfo=timezone.utc).timestamp() * 1000)

        return StepResponse(
            id=record.id,
            patient_id=str(record.patient_id),
            study_id=str(record.study_id),
            step_count=record.step_count,
            unit=record.unit,
            measured_at=_ms(record.measured_at),
            data_type="step",
        )
