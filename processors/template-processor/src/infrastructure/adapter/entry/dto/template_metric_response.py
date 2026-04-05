from uuid import UUID

from pydantic import BaseModel


class TemplateMetricResponse(BaseModel):
    id: UUID
    patient_id: str
    study_id: str
    measure_value: float
    measured_at: int
