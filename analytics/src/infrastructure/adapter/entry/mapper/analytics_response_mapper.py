from datetime import timezone

from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.entry.dto.analytics_response import AnalyticsResponse

class AnalyticsResponseMapper:
    def to_response(self, record: AnalyticRecord) -> AnalyticsResponse:
        return AnalyticsResponse(
            id=record.id, 
            study_id=record.study_id, 
            patient_id=record.patient_id, 
            predicted_value=record.predicted_value, 
            predicted_at=int(
                record.predicted_at.replace(tzinfo=timezone.utc).timestamp() * 1000
            )
            if record.predicted_at
            else None,
        )