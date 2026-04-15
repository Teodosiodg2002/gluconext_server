from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import Engine
from sqlalchemy.exc import DBAPIError, OperationalError
from sqlalchemy.orm import Session

from mirroring.domain.exceptions import MirroringStoreUnavailable
from mirroring.domain.model.data_sequence import DataSequence
from mirroring.domain.repository.mirroring_repository import IMirroringRepository
from mirroring.infrastructure.adapter.out.entity.mirrored_data_sequence_entity import MirroredDataSequenceEntity


class PostgresMirroringRepository(IMirroringRepository):
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def get_last_data_sequence(self) -> DataSequence | None:
        try:
            with Session(self._engine) as session:
                stmt = (
                    select(MirroredDataSequenceEntity)
                    .order_by(MirroredDataSequenceEntity.sequence_id.desc())
                    .limit(1)
                )
                entity = session.scalars(stmt).first()
                if entity is None:
                    return None
                snap = entity.snapshot if isinstance(entity.snapshot, dict) else {}
                received = entity.received_by_carp_at
                if received is not None and received.tzinfo is not None:
                    received = received.replace(tzinfo=None)
                return DataSequence(
                    sequence_id=int(entity.sequence_id),
                    patient_id=entity.patient_id or "",
                    study_id=entity.study_id or "",
                    created_at=received,
                    snapshot=snap,
                )
        except (OperationalError, DBAPIError) as exc:
            raise MirroringStoreUnavailable(
                "Error al leer última secuencia en la BD de mirroring"
            ) from exc

    def save_data_sequences(self, data_sequences: list[DataSequence]) -> None:
        if not data_sequences:
            return
        try:
            with Session(self._engine) as session:
                values = [
                    {
                        "sequence_id": data_sequence.sequence_id,
                        "patient_id": data_sequence.patient_id,
                        "study_id": data_sequence.study_id,
                        "snapshot": data_sequence.snapshot,
                        "received_by_carp_at": data_sequence.created_at,
                    }
                    for data_sequence in data_sequences
                ]
                session.execute(
                    insert(MirroredDataSequenceEntity)
                    .values(values)
                    .on_conflict_do_nothing(index_elements=["sequence_id"])
                )
                session.commit()
        except (OperationalError, DBAPIError) as exc:
            raise MirroringStoreUnavailable(
                "Error al persistir secuencias en la BD de mirroring"
            ) from exc
