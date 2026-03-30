from datetime import datetime, timezone

from domain.model.template_metric_record import TemplateMetricRecord
from infrastructure.adapter.entry.mapper.template_metric_response_mapper import (
    TemplateMetricResponseMapper,
)


def test_to_response():
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    record = TemplateMetricRecord(
        patient_id="123",
        study_id="456",
        measure_value=77.7,
        measured_at=measured_at,
        id=42,
    )
    mapper = TemplateMetricResponseMapper()
    response = mapper.to_response(record)

    assert response.id == 42
    assert response.patient_id == "123"
    assert response.study_id == "456"
    assert response.measure_value == 77.7
    assert response.measured_at == int(
        measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000
    )
