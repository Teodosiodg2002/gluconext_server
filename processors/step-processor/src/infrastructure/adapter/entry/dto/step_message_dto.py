from pydantic import BaseModel


class StepMessageDto(BaseModel):
    patient_id: str
    study_id: str
    step_count: int
    timestamp: int
