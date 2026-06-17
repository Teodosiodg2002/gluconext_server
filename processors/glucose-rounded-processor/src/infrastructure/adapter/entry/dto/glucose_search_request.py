from typing import Optional
from pydantic import BaseModel
from datetime import datetime

class GlucoseSearchRequest(BaseModel):
    patientId: Optional[str] = None
    studyId: Optional[str] = None
    startDate: Optional[datetime] = None
    endDate: Optional[datetime] = None
    limit: Optional[int] = None
    