class GlucoseRecord:
    def __init__(self, patient_id: str, study_id: str, glucose_value: float, timestamp: int):
        self.patient_id = patient_id
        self.study_id = study_id
        self.glucose_value = glucose_value
        self.timestamp = timestamp

    def to_dict(self):
        return {
            "patient_id": self.patient_id,
            "study_id": self.study_id,
            "glucose_value": self.glucose_value,
            "timestamp": self.timestamp
        }
