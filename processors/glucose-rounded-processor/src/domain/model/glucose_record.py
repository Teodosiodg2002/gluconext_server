from datetime import datetime

class GlucoseRecord:
    def __init__(
        self, 
        patient_id: str, 
        study_id: str, 
        glucose_value: float, 
        measured_at: datetime, 
        id: int | None = None, 
        measured_at_rounded: datetime | None = None, 
        processed_at: datetime | None = None
    ):
        self.id = id
        self.patient_id = patient_id
        self.study_id = study_id
        self.glucose_value = glucose_value
        self.measured_at = measured_at
        self.measured_at_rounded = measured_at_rounded
        self.processed_at = processed_at

    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "study_id": self.study_id,
            "glucose_value": self.glucose_value,
            "measured_at": self.measured_at.timestamp() * 1000,
            "measured_at_rounded": self.measured_at_rounded.timestamp() * 1000 if self.measured_at_rounded else None,
            "processed_at": self.processed_at.timestamp() * 1000 if self.processed_at else None
        }
