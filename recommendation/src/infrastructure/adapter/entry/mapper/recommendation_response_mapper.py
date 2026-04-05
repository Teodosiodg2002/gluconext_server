from datetime import timezone

from domain.model.recommendation_record import RecommendationRecord
from infrastructure.adapter.entry.dto.recommendation_response import RecommendationResponse


class RecommendationResponseMapper:
    def to_response(self, record: RecommendationRecord) -> RecommendationResponse:
        return RecommendationResponse(
            id=record.id,
            study_id=record.study_id,
            patient_id=record.patient_id,
            analytic_id=record.analytic_id,
            predicted_value=record.predicted_value,
            recommendation_text=record.recommendation_text,
            created_at=int(
                record.created_at.replace(tzinfo=timezone.utc).timestamp() * 1000
            )
            if record.created_at
            else 0,
        )
