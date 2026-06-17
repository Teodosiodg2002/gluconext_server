from fastapi import APIRouter

from application.service.glucose_service import GlucoseService
from infrastructure.adapter.entry.dto.glucose_batch_search_request import GlucoseBatchSearchRequest
from infrastructure.adapter.entry.dto.glucose_batch_search_response import GlucoseBatchSearchResponse
from infrastructure.adapter.entry.dto.glucose_search_request import GlucoseSearchRequest
from infrastructure.adapter.entry.mapper.glucose_response_mapper import GlucoseResponseMapper
from infrastructure.adapter.entry.mapper.glucose_search_mapper import GlucoseSearchMapper

def create_router(service: GlucoseService) -> APIRouter:
    router = APIRouter()
    response_mapper = GlucoseResponseMapper()
    search_mapper = GlucoseSearchMapper()

    @router.post("/data")
    def get_glucose_data(request: GlucoseSearchRequest):
        criteria = search_mapper.to_model(request)
        records = service.get_glucose_data(criteria)
        return [response_mapper.to_response(record) for record in records]

    @router.post("/data/batch")
    def get_glucose_data_batch(request: GlucoseBatchSearchRequest) -> GlucoseBatchSearchResponse:
        results = []
        for query in request.queries:
            criteria = search_mapper.to_model(query)
            records = service.get_glucose_data(criteria)
            results.append([response_mapper.to_response(record) for record in records])
        return GlucoseBatchSearchResponse(results=results)
        
    return router
