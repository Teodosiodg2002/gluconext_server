from pydantic import BaseModel
from datetime import datetime

class GlucoseResponse(BaseModel):
    id: int
    studyId: str
    patientId: str
    glucoseValue: float
    measuredAt: datetime
