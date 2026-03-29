from domain.model.criteria import Criteria
from infrastructure.adapter.entry.dto.template_metric_search_request import (
    TemplateMetricSearchRequest,
)


class TemplateMetricSearchMapper:
    def to_model(self, request: TemplateMetricSearchRequest) -> Criteria:
        return Criteria(
            patient_id=request.patientId,
            study_id=request.studyId,
            start_date=request.startDate,
            end_date=request.endDate,
        )
