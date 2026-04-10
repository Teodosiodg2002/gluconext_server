
from pydantic import BaseModel

class RecommendationMessageDto(BaseModel):
    study_id: str
    patient_id: str
    predicted_value: float
    analytic_id: str