from fastapi import APIRouter, HTTPException

from application.service.step_service import StepService
from infrastructure.adapter.entry.dto.step_search_request import StepSearchRequest
from infrastructure.adapter.entry.mapper.step_response_mapper import StepResponseMapper
from infrastructure.adapter.entry.mapper.step_search_mapper import StepSearchMapper


def create_router(service: StepService) -> APIRouter:
    router = APIRouter()

    @router.post("/data")
    def get_step_data(request: StepSearchRequest):
        criteria = StepSearchMapper().to_model(request)
        records = service.get_step_data(criteria)
        if not records:
            raise HTTPException(status_code=404, detail="Step data not found")
        return [StepResponseMapper().to_response(record) for record in records]

    return router
