from fastapi import APIRouter, HTTPException

from application.service.template_metric_service import TemplateMetricService
from infrastructure.adapter.entry.dto.template_metric_search_request import (
    TemplateMetricSearchRequest,
)
from infrastructure.adapter.entry.mapper.template_metric_response_mapper import (
    TemplateMetricResponseMapper,
)
from infrastructure.adapter.entry.mapper.template_metric_search_mapper import (
    TemplateMetricSearchMapper,
)


def create_router(service: TemplateMetricService) -> APIRouter:
    router = APIRouter()

    @router.post("/data")
    def get_template_metric_data(request: TemplateMetricSearchRequest):
        criteria = TemplateMetricSearchMapper().to_model(request)
        records = service.get_template_metric_data(criteria)
        if not records:
            raise HTTPException(
                status_code=404, detail="Template metric data not found"
            )
        return [
            TemplateMetricResponseMapper().to_response(record) for record in records
        ]

    return router
