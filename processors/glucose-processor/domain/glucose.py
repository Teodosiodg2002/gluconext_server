from datetime import datetime
from typing import Optional

class GlucoseCriteria:
    def __init__(self, user_id: Optional[str] = None, study_id: Optional[str] = None, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None):
        self.user_id = user_id
        self.study_id = study_id
        self.start_date = start_date
        self.end_date = end_date

class GlucoseRecord:
    def __init__(self, patient_id: str, study_id: str, glucose_value: float, timestamp: datetime):
        self.patient_id = patient_id
        self.study_id = study_id
        self.glucose_value = glucose_value
        self.timestamp = timestamp

    def to_dict(self):
        return {
            "patient_id": self.patient_id,
            "study_id": self.study_id,
            "glucose_value": self.glucose_value,
            "timestamp": self.timestamp.isoformat() if isinstance(self.timestamp, datetime) else self.timestamp
        }
