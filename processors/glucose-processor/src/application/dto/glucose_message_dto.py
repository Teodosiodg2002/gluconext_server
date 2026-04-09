from pydantic import BaseModel


class GlucoseMessageDto(BaseModel):
    patient_id: str
    study_id: str
    value: float
    unit: str
    source_id: int
    event_id: str
    measured_at: int
