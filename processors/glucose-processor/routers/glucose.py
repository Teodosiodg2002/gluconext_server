
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from domain.glucose import GlucoseCriteria
from .glucose_repository import GlucoseRepository

router = APIRouter()

class GlucoseSearchRequest(BaseModel):
    userId: Optional[str] = None
    studyId: Optional[str] = None
    startDate: Optional[datetime] = None
    endDate: Optional[datetime] = None

@router.post("/glucose-data")
def get_glucose_data(request: GlucoseSearchRequest):
    criteria = GlucoseCriteria(user_id=request.userId, study_id=request.studyId, start_date=request.startDate, end_date=request.endDate)
    repository = GlucoseRepository()
    records = repository.fetch(criteria)
    return [record.to_dict() for record in records]