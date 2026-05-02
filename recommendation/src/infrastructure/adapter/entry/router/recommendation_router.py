from fastapi import APIRouter

from application.service.recommendation_service import RecommendationService
from infrastructure.adapter.entry.dto.recommendation_search_request import RecommendationSearchRequest
from infrastructure.adapter.entry.mapper.recommendation_search_mapper import RecommendationSearchMapper
from infrastructure.adapter.entry.dto.recommendation_response import RecommendationResponse
from infrastructure.adapter.entry.mapper.recommendation_response_mapper import RecommendationResponseMapper


def create_router(service: RecommendationService) -> APIRouter:
    router = APIRouter()
    response_mapper = RecommendationResponseMapper()

    @router.post("/recommendations-queries/latest")
    def get_latest_recommendation(request: RecommendationSearchRequest):
        criteria = RecommendationSearchMapper().to_model(request)
        record = service.get_latest_recommendation(criteria)
        if record is None:
            return RecommendationResponse(recommendations=[])
        return RecommendationResponse(recommendations=[response_mapper.to_dto(record)])

    @router.post("/recommendations-queries")
    def get_recommendations(request: RecommendationSearchRequest):
        criteria = RecommendationSearchMapper().to_model(request)
        records = service.get_recommendations(criteria)
        if not records:
            return RecommendationResponse(recommendations=[])
        return RecommendationResponse(
            recommendations=[response_mapper.to_dto(record) for record in records]
        )

    return router
