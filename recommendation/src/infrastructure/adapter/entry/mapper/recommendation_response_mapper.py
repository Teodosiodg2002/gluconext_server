from domain.model.recommendation_record import RecommendationRecord
from infrastructure.adapter.entry.dto.recommendation_response import RecommendationItemResponse


class RecommendationResponseMapper:
    def to_dto(self, record: RecommendationRecord) -> RecommendationItemResponse:
        return RecommendationItemResponse(
            study_id=record.study_id,
            patient_id=record.patient_id,
            analytic_id=record.analytic_id,
            predicted_value=record.predicted_value,
            recommendation_text=record.recommendation_text,
            created_at=record.created_at,
            id=record.id,
        )
