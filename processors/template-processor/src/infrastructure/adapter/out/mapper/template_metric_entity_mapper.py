from domain.model.template_metric_record import TemplateMetricRecord
from infrastructure.adapter.out.entity.processed_template_metric_entity import (
    ProcessedTemplateMetricEntity,
)


class TemplateMetricEntityMapper:
    def to_model(self, entity: ProcessedTemplateMetricEntity) -> TemplateMetricRecord:
        return TemplateMetricRecord(
            id=entity.id,
            patient_id=entity.patient_id,
            study_id=entity.study_id,
            measure_value=entity.measure_value,
            measured_at=entity.measured_at,
            processed_at=entity.processed_at,
        )

    def to_entity(self, record: TemplateMetricRecord) -> ProcessedTemplateMetricEntity:
        return ProcessedTemplateMetricEntity(
            patient_id=record.patient_id,
            study_id=record.study_id,
            measure_value=record.measure_value,
            measured_at=record.measured_at,
            processed_at=record.processed_at,
        )
