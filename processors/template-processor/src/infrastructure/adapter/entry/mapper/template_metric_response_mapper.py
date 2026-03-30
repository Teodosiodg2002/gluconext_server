from datetime import timezone

from domain.model.template_metric_record import TemplateMetricRecord
from infrastructure.adapter.entry.dto.template_metric_response import (
    TemplateMetricResponse,
)


class TemplateMetricResponseMapper:
    def to_response(self, record: TemplateMetricRecord) -> TemplateMetricResponse:
        measured_at_ms = (
            int(record.measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000)
            if record.measured_at
            else 0
        )
        return TemplateMetricResponse(
            id=record.id,
            patient_id=record.patient_id,
            study_id=record.study_id,
            measure_value=record.measure_value,
            measured_at=measured_at_ms,
        )
