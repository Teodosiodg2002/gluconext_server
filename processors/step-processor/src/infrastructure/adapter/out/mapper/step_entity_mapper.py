from domain.model.step_record import StepRecord
from infrastructure.adapter.out.entity.processed_step_entity import (
    ProcessedStepEntity,
)


class StepEntityMapper:
    def to_model(self, entity: ProcessedStepEntity) -> StepRecord:
        return StepRecord(
            id=entity.id,
            patient_id=entity.patient_id,
            study_id=entity.study_id,
            step_count=entity.step_count,
            measured_at=entity.measured_at,
            processed_at=entity.processed_at,
        )

    def to_entity(self, record: StepRecord) -> ProcessedStepEntity:
        return ProcessedStepEntity(
            patient_id=record.patient_id,
            study_id=record.study_id,
            step_count=record.step_count,
            measured_at=record.measured_at,
            processed_at=record.processed_at,
        )
