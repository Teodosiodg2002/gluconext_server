from fastapi import APIRouter
from fastapi import HTTPException

from application.service.recommendation_service import RecommendationService
from infrastructure.adapter.entry.dto.recommendation_search_request import RecommendationSearchRequest
from infrastructure.adapter.entry.mapper.recommendation_response_mapper import RecommendationResponseMapper


def create_router(service: RecommendationService) -> APIRouter:
    router = APIRouter()

    @router.post("/recommendations")
    def get_latest_recommendation(request: RecommendationSearchRequest):
        record = service.get_latest_recommendation(request.studyId, request.patientId)
        if record is None:
            raise HTTPException(status_code=404, detail="Recommendation not found")
        return RecommendationResponseMapper().to_response(record)

    return router
