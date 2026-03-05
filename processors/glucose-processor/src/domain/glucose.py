from datetime import datetime


class GlucoseRecord:
    def __init__(self, patient_id: str, study_id: str, glucose_value: float, measured_at: datetime):
        self.patient_id = patient_id
        self.study_id = study_id
        self.glucose_value = glucose_value
        self.measured_at = measured_at

    def to_dict(self):
        return {
            "patient_id": self.patient_id,
            "study_id": self.study_id,
            "glucose_value": self.glucose_value,
            "measured_at": self.measured_at.timestamp() * 1000
        }
