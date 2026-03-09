from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.entry.dto.glucose_response import GlucoseResponse

class GlucoseResponseMapper:
    def to_response(self, record: GlucoseRecord) -> GlucoseResponse:
        return GlucoseResponse(
            id=record.id, 
            study_id=record.study_id, 
            patient_id=record.patient_id, 
            glucose_value=record.glucose_value, 
            measured_at=record.measured_at.timestamp() * 1000 if record.measured_at else None,
            measured_at_rounded=record.measured_at_rounded.timestamp() * 1000 if record.measured_at_rounded else None   
        )