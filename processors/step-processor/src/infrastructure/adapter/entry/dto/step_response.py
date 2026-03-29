from pydantic import BaseModel


class StepResponse(BaseModel):
    id: int
    patient_id: str
    study_id: str
    step_count: int
    measured_at: int
