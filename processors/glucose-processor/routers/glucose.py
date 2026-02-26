
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from domain.glucose import GlucoseCriteria
from .glucose_repository import GlucoseRepository

router = APIRouter()

class GlucoseSearchRequest(BaseModel):
    user_id: Optional[str] = None
    study_id: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

@router.post("/glucose-data")
def get_glucose_data(request: GlucoseSearchRequest):
    criteria = GlucoseCriteria(user_id=request.user_id, study_id=request.study_id, start_date=request.start_date, end_date=request.end_date)
    repository = GlucoseRepository()
    records = repository.fetch(criteria)
    return [record.to_dict() for record in records]