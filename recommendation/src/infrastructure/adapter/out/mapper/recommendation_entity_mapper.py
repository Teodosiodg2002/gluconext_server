from domain.model.recommendation_record import RecommendationRecord
from infrastructure.adapter.out.entity.recommendation_entity import RecommendationEntity


class RecommendationEntityMapper:
    def to_model(self, entity: RecommendationEntity) -> RecommendationRecord:
        return RecommendationRecord(
            id=entity.id,
            study_id=entity.study_id,
            patient_id=entity.patient_id,
            analytic_id=entity.analytic_id,
            predicted_value=entity.predicted_value,
            recommendation_text=entity.recommendation_text,
            created_at=entity.created_at,
        )

    def to_entity(self, record: RecommendationRecord) -> RecommendationEntity:
        return RecommendationEntity(
            study_id=record.study_id,
            patient_id=record.patient_id,
            analytic_id=record.analytic_id,
            predicted_value=record.predicted_value,
            recommendation_text=record.recommendation_text,
            created_at=record.created_at,
        )
