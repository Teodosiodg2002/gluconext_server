from datetime import datetime, timezone

from infrastructure.adapter.entry.dto.template_metric_message_dto import (
    TemplateMetricMessageDto,
)
from infrastructure.adapter.entry.mapper.template_metric_message_dto_mapper import (
    TemplateMetricMessageDtoMapper,
)


def test_to_model():
    dto = TemplateMetricMessageDto(
        patient_id="123",
        study_id="456",
        measure_value=99.9,
        timestamp=int(
            datetime(2026, 3, 14, 10, 0, 0, tzinfo=timezone.utc).timestamp() * 1000
        ),
    )
    mapper = TemplateMetricMessageDtoMapper()
    record = mapper.to_model(dto)

    assert record.patient_id == "123"
    assert record.study_id == "456"
    assert record.measure_value == 99.9
    assert record.measured_at == datetime(2026, 3, 14, 10, 0, 0)
