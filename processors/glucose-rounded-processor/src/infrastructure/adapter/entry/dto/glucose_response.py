from uuid import UUID

from pydantic import BaseModel


class GlucoseResponse(BaseModel):
    id: UUID
    study_id: str
    patient_id: str
    glucose_value: float
    measured_at: int
    measured_at_rounded: int
