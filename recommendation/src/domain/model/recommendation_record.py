from datetime import datetime
from uuid import UUID


class RecommendationRecord:
    def __init__(
        self,
        study_id: UUID,
        patient_id: UUID,
        analytic_id: UUID | None,
        predicted_value: float,
        recommendation_text: str,
        created_at: datetime | None = None,
        id: UUID | None = None,
    ):
        self.study_id = study_id
        self.patient_id = patient_id
        self.analytic_id = analytic_id
        # TFM (US #7, tarea #14): todas las predicciones que dan este aviso; al crearlo, solo la suya.
        self.analytic_ids: list[UUID] = [analytic_id] if analytic_id else []
        self.predicted_value = predicted_value
        self.recommendation_text = recommendation_text
        self.created_at = created_at
        self.id = id
