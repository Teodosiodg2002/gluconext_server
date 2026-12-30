# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from typing import Optional
from pydantic import BaseModel
from datetime import datetime

class AnalyticsSearchRequest(BaseModel):
    patientId: Optional[str] = None
    studyId: Optional[str] = None
    startDate: Optional[datetime] = None
    endDate: Optional[datetime] = None
    
