# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from fastapi import APIRouter, HTTPException

from application.service.analytics_service import AnalyticsService
from infrastructure.adapter.entry.dto.analytics_search_request import AnalyticsSearchRequest
from infrastructure.adapter.entry.mapper.analytics_search_mapper import AnalyticsSearchMapper
from infrastructure.adapter.entry.mapper.analytics_response_mapper import AnalyticsResponseMapper


def create_router(service: AnalyticsService) -> APIRouter:
    router = APIRouter()

    @router.post("/analytics-queries")
    def get_analytics_data(request: AnalyticsSearchRequest):
        criteria = AnalyticsSearchMapper().to_model(request)
        records = service.get_analytics_data(criteria)
        if not records:
            return []
        return [AnalyticsResponseMapper().to_response(record) for record in records]

    return router
