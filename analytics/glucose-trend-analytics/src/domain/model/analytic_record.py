from datetime import datetime
from uuid import UUID


class AnalyticRecord:
    def __init__(
        self,
        study_id: str,
        patient_id: str,
        trend: str,
        id: UUID | None = None
    ):
        self.study_id = study_id
        self.patient_id = patient_id
        self.trend = trend
        self.id = id