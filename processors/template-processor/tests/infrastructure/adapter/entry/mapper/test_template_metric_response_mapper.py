from datetime import datetime, timezone
from uuid import UUID

from domain.model.template_metric_record import TemplateMetricRecord

_TID = UUID("550e8400-e29b-41d4-a716-446655440031")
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
        id=_TID,
    )
    mapper = TemplateMetricResponseMapper()
    response = mapper.to_response(record)

    assert response.id == _TID
    assert response.patient_id == "123"
    assert response.study_id == "456"
    assert response.measure_value == 77.7
    assert response.measured_at == int(
        measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000
    )
