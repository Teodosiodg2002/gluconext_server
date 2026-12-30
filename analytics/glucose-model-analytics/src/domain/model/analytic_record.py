# TFM (US #7, tarea #11): como en glucose-weight-linear-analytics, y además qué modelo hizo la predicción.
from datetime import datetime
from uuid import UUID


class AnalyticRecord:
    def __init__(
        self,
        study_id: str,
        patient_id: str,
        predicted_value: float,
        model_name: str,
        predicted_at: datetime | None = None,
        id: UUID | None = None,
    ):
        self.study_id = study_id
        self.patient_id = patient_id
        self.predicted_value = predicted_value
        self.model_name = model_name
        self.predicted_at = predicted_at
        self.id = id
