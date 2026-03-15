from pydantic import BaseModel


class RecommendationResponse(BaseModel):
    id: int
    study_id: str
    patient_id: str
    analytic_id: int | None
    predicted_value: float
    recommendation_text: str
    created_at: int
