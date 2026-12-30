# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from infrastructure.adapter.entry.dto.analytics_search_request import AnalyticsSearchRequest
from domain.model.criteria import Criteria

class AnalyticsSearchMapper:
    def to_model(self, request: AnalyticsSearchRequest) -> Criteria:
        return Criteria(patient_id=request.patientId, study_id=request.studyId, start_date=request.startDate, end_date=request.endDate)
