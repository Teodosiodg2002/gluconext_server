from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class RecommendationSearchRequest(BaseModel):
    patientId: Optional[str] = None
    studyId: Optional[str] = None
    startDate: Optional[datetime] = None
    endDate: Optional[datetime] = None
