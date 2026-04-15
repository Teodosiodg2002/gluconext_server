from uuid import UUID

from pydantic import BaseModel


class StepResponse(BaseModel):
    id: UUID
    patient_id: str
    study_id: str
    step_count: int
    unit: str
    measured_at: int
    data_type: str
