from pydantic import BaseModel
from datetime import datetime
from uuid import UUID


class RecommendationItemResponse(BaseModel):
    study_id: UUID
    patient_id: UUID
    analytic_id: UUID | None
    predicted_value: float
    recommendation_text: str
    created_at: datetime | None = None
    id: UUID | None = None

class RecommendationResponse(BaseModel):
    recommendations: list[RecommendationItemResponse]