from datetime import datetime, timezone
from uuid import UUID


class StepRecord:
    def __init__(
        self,
        patient_id: str,
        study_id: str,
        step_count: int,
        unit: str,
        measured_at: datetime,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ):
        self.patient_id = patient_id
        self.study_id = study_id
        self.step_count = step_count
        self.unit = unit
        self.measured_at = measured_at
        self.created_at = created_at
        self.updated_at = updated_at

    def to_dict(self):
        return {
            "patient_id": self.patient_id,
            "study_id": self.study_id,
            "step_count": self.step_count,
            "unit": self.unit,
            "measured_at": self.measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000,
            "created_at": self.created_at.replace(tzinfo=timezone.utc).timestamp() * 1000,
            "updated_at": self.updated_at.replace(tzinfo=timezone.utc).timestamp() * 1000,
        }
