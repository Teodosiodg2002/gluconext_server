from pydantic import BaseModel
from datetime import datetime


class GlucoseResponse(BaseModel):
    id: int
    patient_id: str
    study_id: str
    glucose_value: float
    measured_at: int  # timestamp en milisegundos
