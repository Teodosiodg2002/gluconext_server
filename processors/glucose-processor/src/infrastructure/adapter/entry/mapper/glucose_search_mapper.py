from domain.model.criteria import Criteria
from infrastructure.adapter.entry.dto.glucose_search_request import GlucoseSearchRequest


class GlucoseSearchMapper:
    def to_model(self, request: GlucoseSearchRequest) -> Criteria:
        return Criteria(
            patient_id=request.patientId,
            study_id=request.studyId,
            start_date=request.startDate,
            end_date=request.endDate,
            limit=request.limit,
        )
