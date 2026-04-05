from uuid import UUID

from pydantic import BaseModel


class RecommendationResponse(BaseModel):
    id: UUID
    study_id: str
    patient_id: str
    analytic_id: UUID | None
    predicted_value: float
    recommendation_text: str
    created_at: int
