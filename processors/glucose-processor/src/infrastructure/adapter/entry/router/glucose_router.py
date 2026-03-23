from fastapi import APIRouter, HTTPException

from application.service.glucose_service import GlucoseService
from infrastructure.adapter.entry.dto.glucose_search_request import GlucoseSearchRequest
from infrastructure.adapter.entry.mapper.glucose_response_mapper import GlucoseResponseMapper
from infrastructure.adapter.entry.mapper.glucose_search_mapper import GlucoseSearchMapper

def create_router(service: GlucoseService) -> APIRouter:
    router = APIRouter()

    @router.post("/data")
    def get_glucose_data(request: GlucoseSearchRequest):
        criteria = GlucoseSearchMapper().to_model(request)
        records = service.get_glucose_data(criteria)
        if not records:
            raise HTTPException(status_code=404, detail="Glucose data not found")
        return [GlucoseResponseMapper().to_response(record) for record in records]
        
    return router
