from datetime import timezone
from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.entry.dto.analytics_response import AnalyticsResponse

class AnalyticsResponseMapper:
    def to_response(self, record: AnalyticRecord) -> AnalyticsResponse:
        return AnalyticsResponse(
            id=record.id, 
            study_id=record.study_id, 
            patient_id=record.patient_id, 
            trend=record.trend,
            analytics_type="glucose_trend"
        )