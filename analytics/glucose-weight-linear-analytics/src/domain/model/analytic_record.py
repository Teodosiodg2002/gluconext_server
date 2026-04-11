from datetime import datetime, timezone, timedelta
from uuid import UUID


class AnalyticRecord:
    def __init__(
        self,
        study_id: str,
        patient_id: str,
        predicted_value: float,
        predicted_at: datetime | None = None,
        id: UUID | None = None
    ):
        self.study_id = study_id
        self.patient_id = patient_id
        self.predicted_value = predicted_value
        self.predicted_at = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(minutes=30)
        self.id = id