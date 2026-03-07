from pydantic import BaseModel


class GlucoseMessageDto(BaseModel):
    patient_id: str
    study_id: str
    glucose_mg_dl: float
    timestamp: int
