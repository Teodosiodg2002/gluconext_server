from typing import Optional
from datetime import datetime

from pydantic import BaseModel


class TemplateMetricSearchRequest(BaseModel):
    patientId: Optional[str] = None
    studyId: Optional[str] = None
    startDate: Optional[datetime] = None
    endDate: Optional[datetime] = None
