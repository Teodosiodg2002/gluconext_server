from datetime import timezone

from domain.model.step_record import StepRecord
from infrastructure.adapter.entry.dto.step_response import StepResponse


class StepResponseMapper:
    def to_response(self, record: StepRecord) -> StepResponse:
        measured_at_ms = (
            int(record.measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000)
            if record.measured_at
            else 0
        )
        return StepResponse(
            id=record.id,
            patient_id=str(record.patient_id),
            study_id=str(record.study_id),
            step_count=record.step_count,
            unit=record.unit,
            measured_at=measured_at_ms,
            data_type="step",
        )
