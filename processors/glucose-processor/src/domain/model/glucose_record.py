from datetime import datetime, timezone
from uuid import UUID


class GlucoseRecord:
    def __init__(
        self,
        patient_id: str,
        study_id: str,
        glucose_value: float,
        unit: str,
        measured_at: datetime,
        id: UUID | None = None,
    ):
        self.id = id
        self.patient_id = patient_id
        self.study_id = study_id
        self.glucose_value = glucose_value
        self.unit = unit
        self.measured_at = measured_at

    def to_dict(self):
        return {
            "id": str(self.id) if self.id is not None else None,
            "patient_id": self.patient_id,
            "study_id": self.study_id,
            "glucose_value": self.glucose_value,
            "unit": self.unit,
            "measured_at": self.measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000
        }
