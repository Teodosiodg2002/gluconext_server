from pydantic import BaseModel


class TemplateMetricResponse(BaseModel):
    id: int
    patient_id: str
    study_id: str
    measure_value: float
    measured_at: int
