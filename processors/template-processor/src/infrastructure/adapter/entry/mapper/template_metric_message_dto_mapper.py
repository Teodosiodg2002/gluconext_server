from datetime import datetime, timezone

from domain.model.template_metric_record import TemplateMetricRecord
from infrastructure.adapter.entry.dto.template_metric_message_dto import (
    TemplateMetricMessageDto,
)


class TemplateMetricMessageDtoMapper:
    def to_model(self, message: TemplateMetricMessageDto) -> TemplateMetricRecord:
        return TemplateMetricRecord(
            patient_id=message.patient_id,
            study_id=message.study_id,
            measure_value=message.measure_value,
            measured_at=datetime.fromtimestamp(
                message.timestamp / 1000.0, tz=timezone.utc
            ).replace(tzinfo=None),
        )
