from pydantic import BaseModel
from datetime import datetime
from uuid import UUID


class RecommendationItemResponse(BaseModel):
    study_id: UUID
    patient_id: UUID
    analytic_id: UUID | None
    analytic_ids: list[UUID]  # TFM (US #7, tarea #14): todas las predicciones que coinciden
    predicted_value: float
    predicted_at: int | None = None
    recommendation_text: str
    created_at: int
    id: UUID | None = None

class RecommendationResponse(BaseModel):
    recommendations: list[RecommendationItemResponse]