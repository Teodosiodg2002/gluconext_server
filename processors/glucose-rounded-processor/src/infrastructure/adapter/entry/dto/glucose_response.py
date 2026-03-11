from pydantic import BaseModel
from datetime import datetime

class GlucoseResponse(BaseModel):
    id: int
    study_id: str
    patient_id: str
    glucose_value: float
    measured_at: int
    measured_at_rounded: int
