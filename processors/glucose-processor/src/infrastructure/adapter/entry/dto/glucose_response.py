from uuid import UUID

from pydantic import BaseModel


class GlucoseResponse(BaseModel):
    id: UUID
    patient_id: str
    study_id: str
    glucose_value: float
    unit: str
    measured_at: int
    data_type: str