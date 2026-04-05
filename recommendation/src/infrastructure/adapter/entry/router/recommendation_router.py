from fastapi import APIRouter
from fastapi import HTTPException

from application.service.recommendation_service import RecommendationService
from infrastructure.adapter.entry.dto.recommendation_search_request import RecommendationSearchRequest
from infrastructure.adapter.entry.mapper.recommendation_search_mapper import RecommendationSearchMapper
from infrastructure.adapter.entry.mapper.recommendation_response_mapper import RecommendationResponseMapper


def create_router(service: RecommendationService) -> APIRouter:
    router = APIRouter()

    @router.post("/recommendations-queries/latest")
    def get_latest_recommendation(request: RecommendationSearchRequest):
        criteria = RecommendationSearchMapper().to_model(request)
        record = service.get_latest_recommendation(criteria)
        if record is None:
            raise HTTPException(status_code=404, detail="Recommendation not found")
        return RecommendationResponseMapper().to_response(record)

    @router.post("/recommendations-queries")
    def get_recommendations(request: RecommendationSearchRequest):
        criteria = RecommendationSearchMapper().to_model(request)
        records = service.get_recommendations(criteria)
        if not records:
            raise HTTPException(status_code=404, detail="Recommendations not found")
        return [RecommendationResponseMapper().to_response(record) for record in records]

    return router
