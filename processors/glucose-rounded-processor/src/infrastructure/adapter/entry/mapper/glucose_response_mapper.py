from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.entry.dto.glucose_response import GlucoseResponse

class GlucoseResponseMapper:
    def to_response(self, record: GlucoseRecord) -> GlucoseResponse:
        return GlucoseResponse(id=record.id, studyId=record.study_id, patientId=record.patient_id, glucoseValue=record.glucose_value, measuredAt=record.measured_at)