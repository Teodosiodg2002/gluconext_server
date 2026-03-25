from datetime import datetime

from infrastructure.adapter.entry.dto.template_metric_search_request import (
    TemplateMetricSearchRequest,
)
from infrastructure.adapter.entry.mapper.template_metric_search_mapper import (
    TemplateMetricSearchMapper,
)


def test_to_model():
    start = datetime(2025, 1, 1, 0, 0, 0)
    end = datetime(2025, 3, 14, 23, 59, 59)
    request = TemplateMetricSearchRequest(
        patientId="123",
        studyId="456",
        startDate=start,
        endDate=end,
    )
    mapper = TemplateMetricSearchMapper()
    criteria = mapper.to_model(request)

    assert criteria.patient_id == "123"
    assert criteria.study_id == "456"
    assert criteria.start_date == start
    assert criteria.end_date == end


def test_to_model_with_optional_values():
    request = TemplateMetricSearchRequest()
    mapper = TemplateMetricSearchMapper()

    criteria = mapper.to_model(request)

    assert criteria.patient_id is None
    assert criteria.study_id is None
    assert criteria.start_date is None
    assert criteria.end_date is None
