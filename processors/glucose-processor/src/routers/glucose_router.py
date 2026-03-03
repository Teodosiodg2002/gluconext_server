
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from domain.criteria import Criteria
from repository.glucose_repository import GlucoseRepository
from services.glucose_service import GlucoseService

router = APIRouter()

class GlucoseSearchRequest(BaseModel):
    patientId: Optional[str] = None
    studyId: Optional[str] = None
    startDate: Optional[datetime] = None
    endDate: Optional[datetime] = None
    

@router.post("/glucose-data")
def get_glucose_data(request: GlucoseSearchRequest, service: GlucoseService = Depends(GlucoseService)):
    criteria = Criteria(patient_id=request.patientId, study_id=request.studyId, start_date=request.startDate, end_date=request.endDate)
    records = service.get_glucose_data(criteria)
    for record in records:
        print(record.to_dict())
        
    return [record.to_dict() for record in records]