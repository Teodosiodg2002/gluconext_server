from domain.model.step_record import StepRecord
from infrastructure.adapter.out.entity.processed_step_entity import (
    ProcessedStepEntity,
)


class StepEntityMapper:
    def to_model(self, entity: ProcessedStepEntity) -> StepRecord:
        return StepRecord(
            patient_id=entity.patient_id,
            study_id=entity.study_id,
            step_count=entity.step_count,
            measured_at=entity.measured_at,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    def to_entity(self, record: StepRecord) -> ProcessedStepEntity:
        return ProcessedStepEntity(
            patient_id=record.patient_id,
            study_id=record.study_id,
            step_count=record.step_count,
            measured_at=record.measured_at,
            created_at=record.created_at,
            updated_at=record.updated_at,
        )
