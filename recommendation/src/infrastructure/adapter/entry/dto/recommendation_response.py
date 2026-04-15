from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class RecommendationResponse(BaseModel):
    id: UUID
    study_id: UUID
    patient_id: UUID
    analytic_id: UUID | None
    predicted_value: float
    recommendation_text: str
    created_at: int
