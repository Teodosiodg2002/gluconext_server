from pydantic import BaseModel
from datetime import datetime
    
class AnalyticsResponse(BaseModel):
    id: int
    study_id: str
    patient_id: str
    predicted_value: float
    predicted_at: int