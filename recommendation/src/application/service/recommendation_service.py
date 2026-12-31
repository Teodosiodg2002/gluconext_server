from datetime import timedelta
from uuid import UUID

from application.dto.recommendation_message_dto import RecommendationMessageDto
from domain.model.criteria import Criteria
from domain.model.recommendation_record import RecommendationRecord
from domain.repository.recommendation_repository import IRecommendationRepository


def _to_uuid(value: str | UUID) -> UUID:
    return value if isinstance(value, UUID) else UUID(value)

THRESHOLD_LOW = 70
THRESHOLD_HIGH = 180

# TFM (US #7, tarea #14): el mensaje no dice de qué lectura sale cada predicción, así que se decide por el tiempo.
# Las de una misma lectura llegan con segundos de diferencia.
SAME_READING = timedelta(minutes=1)


def _recommendation_from_value(predicted_value: float) -> str:
    if predicted_value < THRESHOLD_LOW:
        return "Glucosa baja. Considere tomar un snack o glucosa."
    if predicted_value > THRESHOLD_HIGH:
        return "Glucosa alta. Considere actividad ligera o ajuste de insulina según indicación médica."
    return "Glucosa en rango objetivo. Mantener hábitos actuales."


def join_repeated(records: list[RecommendationRecord]) -> list[RecommendationRecord]:
    """TFM (US #7, tarea #14): junta los avisos que dicen lo mismo de un paciente por la misma lectura.

    Queda el primero, con las predicciones de todos. En la base de datos sigue habiendo uno por predicción.
    """
    joined: list[RecommendationRecord] = []
    last_one: dict[tuple[UUID, UUID, str], RecommendationRecord] = {}
    for record in sorted(records, key=lambda record: record.created_at):
        same_warning = (record.study_id, record.patient_id, record.recommendation_text)
        first = last_one.get(same_warning)
        if first is not None and record.created_at - first.created_at < SAME_READING:
            first.analytic_ids.extend(record.analytic_ids)
        else:
            last_one[same_warning] = record
            joined.append(record)
    return joined


class RecommendationService:
    def __init__(self, recommendation_repository: IRecommendationRepository):
        self.recommendation_repository = recommendation_repository

    def process_analytic(self, message: RecommendationMessageDto) -> None:
        self.process_analytics_batch([message])

    def process_analytics_batch(self, messages: list[RecommendationMessageDto]) -> None:
        if not messages:
            return

        records: list[RecommendationRecord] = []
        for message in messages:
            if not message.study_id or not message.patient_id:
                raise ValueError("Missing study_id or patient_id in message")

            if (
                message.predicted_value > THRESHOLD_LOW
                and message.predicted_value < THRESHOLD_HIGH
            ):
                continue

            records.append(
                RecommendationRecord(
                    study_id=_to_uuid(message.study_id),
                    patient_id=_to_uuid(message.patient_id),
                    analytic_id=_to_uuid(message.analytic_id),
                    predicted_value=message.predicted_value,
                    recommendation_text=_recommendation_from_value(
                        message.predicted_value
                    ),
                )
            )

        if records:
            self.recommendation_repository.save_batch(records)

    def get_latest_recommendation(self, criteria: Criteria) -> RecommendationRecord | None:
        return self.recommendation_repository.find_latest(criteria)

    def get_recommendations(self, criteria: Criteria) -> list[RecommendationRecord]:
        return join_repeated(self.recommendation_repository.fetch(criteria))