from domain.model.recommendation_record import RecommendationRecord
from domain.repository.recommendation_repository import IRecommendationRepository
from domain.model.criteria import Criteria
from application.dto.recommendation_message_dto import RecommendationMessageDto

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

    def process_analytic(self, message: RecommendationMessageDto):
        if not message.study_id or not message.patient_id:
            raise ValueError("Missing study_id or patient_id in message")

        # if message.predicted_value > THRESHOLD_LOW or message.predicted_value < THRESHOLD_HIGH:
        #    return

        recommendation_text = _recommendation_from_value(message.predicted_value)

        record = RecommendationRecord(
            study_id=message.study_id,
            patient_id=message.patient_id,
            analytic_id=message.analytic_id,
            predicted_value=message.predicted_value,
            recommendation_text=recommendation_text,
        )
        
        self.recommendation_repository.save(record)

    def get_latest_recommendation(self, criteria: Criteria) -> RecommendationRecord | None:
        return self.recommendation_repository.find_latest(criteria.study_id, criteria.patient_id)

    def get_recommendations(self, criteria: Criteria) -> list[RecommendationRecord]:
        return self.recommendation_repository.fetch(criteria)