import datetime

from domain.model.recommendation_record import RecommendationRecord
from domain.repository.recommendation_repository import IRecommendationRepository


THRESHOLD_LOW = 70
THRESHOLD_HIGH = 180


def _recommendation_from_value(predicted_value: float) -> str:
    if predicted_value < THRESHOLD_LOW:
        return "Glucosa baja. Considere tomar un snack o glucosa."
    elif predicted_value > THRESHOLD_HIGH:
        return "Glucosa alta. Considere actividad ligera o ajuste de insulina según indicación médica."
    else:
        return "Glucosa en rango objetivo. Mantener hábitos actuales."


class RecommendationService:
    def __init__(self, recommendation_repository: IRecommendationRepository):
        self.recommendation_repository = recommendation_repository

    def process_analytic(
        self,
        study_id: str,
        patient_id: str,
        predicted_value: float,
        analytic_id: int | None = None,
    ) -> RecommendationRecord | None:
        recommendation_text = _recommendation_from_value(predicted_value)
        from datetime import timezone
        now = datetime.datetime.now(timezone.utc)
        record = RecommendationRecord(
            study_id=study_id,
            patient_id=patient_id,
            analytic_id=analytic_id,
            predicted_value=predicted_value,
            recommendation_text=recommendation_text,
            created_at=now,
        )
        return self.recommendation_repository.save(record)

    def get_latest_recommendation(self, study_id: str, patient_id: str) -> RecommendationRecord | None:
        return self.recommendation_repository.find_latest(study_id, patient_id)
