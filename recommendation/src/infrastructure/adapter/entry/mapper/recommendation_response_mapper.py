from datetime import timezone
from domain.model.recommendation_record import RecommendationRecord
from infrastructure.adapter.entry.dto.recommendation_response import RecommendationItemResponse


class RecommendationResponseMapper:
    def to_dto(self, record: RecommendationRecord) -> RecommendationItemResponse:
        def _ms(dt):
            if dt is None:
                return None
            return int(dt.replace(tzinfo=timezone.utc).timestamp() * 1000)

        return RecommendationItemResponse(
            id=record.id,
            study_id=record.study_id,
            patient_id=record.patient_id,
            analytic_id=record.analytic_id,
            analytic_ids=record.analytic_ids,
            predicted_value=record.predicted_value,
            recommendation_text=record.recommendation_text,
            created_at=_ms(record.created_at),
        )
