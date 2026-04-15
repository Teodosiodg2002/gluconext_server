from mirroring.domain.model.data_sequence import DataSequence
from mirroring.infrastructure.adapter.out.entity.mirrored_data_sequence_entity import MirroredDataSequenceEntity

class MirroredDataSequenceEntityMapper:
    def to_model(self, entity: MirroredDataSequenceEntity) -> DataSequence:
        received = entity.received_by_carp_at
        if received is not None and received.tzinfo is not None:
            received = received.replace(tzinfo=None)
        return DataSequence(
            sequence_id=int(entity.sequence_id),
            patient_id=entity.patient_id or "",
            study_id=entity.study_id or "",
            created_at=received,
            snapshot=dict(entity.snapshot) if entity.snapshot is not None else {},
        )