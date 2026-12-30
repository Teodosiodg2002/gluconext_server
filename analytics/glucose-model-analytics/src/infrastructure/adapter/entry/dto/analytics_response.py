# TFM (US #7, tarea #11): como en glucose-weight-linear-analytics, con el nombre del modelo.
from uuid import UUID

from pydantic import BaseModel

class AnalyticsResponse(BaseModel):
    id: UUID
    study_id: str
    patient_id: str
    predicted_value: float
    predicted_at: int
    analytics_type: str
    model_name: str
