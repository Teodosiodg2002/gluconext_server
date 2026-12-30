# TFM (US #7, tarea #11): como en glucose-weight-linear-analytics, con el nombre del modelo.
from datetime import timezone
from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.entry.dto.analytics_response import AnalyticsResponse

class AnalyticsResponseMapper:
    def to_response(self, record: AnalyticRecord) -> AnalyticsResponse:
        def _ms(dt):
            if dt is None:
                return None
            return int(dt.replace(tzinfo=timezone.utc).timestamp() * 1000)

        return AnalyticsResponse(
            id=record.id, 
            study_id=record.study_id, 
            patient_id=record.patient_id, 
            predicted_value=record.predicted_value, 
            predicted_at=_ms(record.predicted_at),
            analytics_type="glucose_model",
            model_name=record.model_name,
        )
