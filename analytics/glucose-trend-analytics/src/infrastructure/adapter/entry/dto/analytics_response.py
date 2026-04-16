from uuid import UUID

from pydantic import BaseModel


class AnalyticsResponse(BaseModel):
    id: UUID
    study_id: str
    patient_id: str
    trend: str
    analytics_type: str
