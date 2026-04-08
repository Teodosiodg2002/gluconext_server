from pydantic import BaseModel


class GlucoseMessageDto(BaseModel):
    patient_id: str
    study_id: str
    value: float
    unit: str
    measured_at: int
