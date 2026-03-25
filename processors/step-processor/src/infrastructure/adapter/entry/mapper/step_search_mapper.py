from domain.model.criteria import Criteria
from infrastructure.adapter.entry.dto.step_search_request import StepSearchRequest


class StepSearchMapper:
    def to_model(self, request: StepSearchRequest) -> Criteria:
        return Criteria(
            patient_id=request.patientId,
            study_id=request.studyId,
            start_date=request.startDate,
            end_date=request.endDate,
        )
