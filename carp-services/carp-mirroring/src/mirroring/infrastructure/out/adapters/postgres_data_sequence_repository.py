from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import DBAPIError, OperationalError

from mirroring.domain.exceptions import MirroringStoreUnavailable
from mirroring.domain.model.data_sequence import DataSequence
from mirroring.domain.repository.data_sequence_repository import IDataSequenceRepository
from mirroring.infrastructure.out.entity.data_stream_ids_entity import DataStreamIdsEntity
from mirroring.infrastructure.out.entity.data_stream_sequence_entity import DataStreamSequenceEntity
from mirroring.infrastructure.out.entity.participant_group_entity import ParticipantGroupEntity

_BATCH_SIZE = 500


def _data_stream_sequence_select_stmt(last_sequence_id: int):
    study_id = (
        ParticipantGroupEntity.snapshot["participations"][0]["invitation"]["applicationData"]["studyId"].astext
    )
    return (
        select(
            DataStreamSequenceEntity.id.label("sequence_id"),
            DataStreamSequenceEntity.created_by.label("user_id"),
            study_id.label("study_id"),
            DataStreamSequenceEntity.snapshot.label("snapshot"),
            DataStreamSequenceEntity.created_at.label("created_at"),
        )
        .select_from(DataStreamSequenceEntity)
        .join(DataStreamIdsEntity, DataStreamSequenceEntity.data_stream_id == DataStreamIdsEntity.id)
        .join(
            ParticipantGroupEntity,
            ParticipantGroupEntity.snapshot["studyDeploymentId"].astext
            == DataStreamIdsEntity.study_deployment_id,
        )
        .where(DataStreamSequenceEntity.id > last_sequence_id)
        .order_by(DataStreamSequenceEntity.id.asc())
        .limit(_BATCH_SIZE)
    )


class PostgresDataSequenceRepository(IDataSequenceRepository):
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def fetch(self, last_sequence_id: int) -> list[DataSequence]:
        try:
            stmt = _data_stream_sequence_select_stmt(last_sequence_id)
            with self._engine.connect() as conn:
                rows = conn.execute(stmt).mappings().all()
            return [_row_to_domain(row) for row in rows]
        except (OperationalError, DBAPIError) as exc:
            raise MirroringStoreUnavailable(
                "Error al leer secuencias desde Postgres CARP"
            ) from exc

def _row_to_domain(row) -> DataSequence:
    sequence_id = row["sequence_id"]
    user_id = row["user_id"]
    study = row["study_id"]
    snapshot = row["snapshot"]
    created_at = row["created_at"]

    return DataSequence(
        sequence_id=sequence_id,
        patient_id=user_id,
        study_id=study,
        snapshot=snapshot,
        created_at=created_at,
    )
