from datetime import datetime

class AnalyticRecord:
    def __init__(
        self, 
        study_id: str, 
        patient_id: str, 
        predicted_value: float, 
        predicted_at: datetime,
        id: int | None = None,
        processed_at: datetime | None = None
    ):
        self.study_id = study_id
        self.patient_id = patient_id
        self.predicted_value = predicted_value
        self.predicted_at = predicted_at
        self.id = id
        self.processed_at = processed_at