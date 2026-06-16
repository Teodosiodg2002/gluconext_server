import datetime
from typing import List
from uuid import UUID

from sqlalchemy import create_engine, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from domain.exceptions.glucose_rounded_store_unavailable import (
    GlucoseRoundedStoreUnavailable,
)
from domain.model.criteria import Criteria
from domain.model.glucose_record import GlucoseRecord
from domain.repository.glucose_repository import IGlucoseRepository
from infrastructure.adapter.out.config.database_config import DatabaseConfig
from infrastructure.adapter.out.entity.processed_glucose_entity import (
    Base,
    ProcessedGlucoseRoundedEntity,
)
from infrastructure.adapter.out.mapper.glucose_entity_mapper import GlucoseEntityMapper

_engine = None


def _batch_lookup_key(
    patient_id: str | UUID,
    study_id: str | UUID,
    measured_at_rounded: datetime.datetime,
) -> tuple[str, str, datetime.datetime]:
    """Normalize DB RETURNING types to match in-memory GlucoseRecord keys."""
    rounded = measured_at_rounded
    if rounded.tzinfo is not None:
        rounded = rounded.replace(tzinfo=None)
    return (str(patient_id), str(study_id), rounded)


def _naive_datetime(value: datetime.datetime) -> datetime.datetime:
    if value.tzinfo is None:
        return value
    return value.replace(tzinfo=None)


def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(DatabaseConfig().database_url)
        Base.metadata.create_all(_engine)
    return _engine


def reset_engine_for_tests() -> None:
    global _engine
    if _engine is not None:
        _engine.dispose()
    _engine = None


class GlucoseSqlAlchemyRepository(IGlucoseRepository):
    def fetch(self, criteria: Criteria) -> List[GlucoseRecord]:
        try:
            with Session(get_engine()) as session:
                stmt = select(ProcessedGlucoseRoundedEntity)

                if criteria.patient_id:
                    stmt = stmt.where(
                        ProcessedGlucoseRoundedEntity.patient_id == criteria.patient_id
                    )
                if criteria.study_id:
                    stmt = stmt.where(
                        ProcessedGlucoseRoundedEntity.study_id == criteria.study_id
                    )
                if criteria.start_date:
                    stmt = stmt.where(
                        ProcessedGlucoseRoundedEntity.measured_at >= criteria.start_date
                    )
                if criteria.end_date:
                    stmt = stmt.where(
                        ProcessedGlucoseRoundedEntity.measured_at <= criteria.end_date
                    )

                stmt = stmt.order_by(
                    ProcessedGlucoseRoundedEntity.measured_at_rounded.desc()
                )
                if criteria.limit is not None:
                    stmt = stmt.limit(criteria.limit)

                rows = session.execute(stmt).scalars().all()

                return [GlucoseEntityMapper().to_model(row) for row in rows]
        except SQLAlchemyError as exc:
            raise GlucoseRoundedStoreUnavailable(
                "Error querying rounded glucose records"
            ) from exc

    def save(self, record: GlucoseRecord) -> GlucoseRecord | None:
        saved = self.save_batch([record])
        return saved[0] if saved else None

    def save_batch(self, records: list[GlucoseRecord]) -> list[GlucoseRecord]:
        if not records:
            return []

        current_date = datetime.datetime.now(datetime.timezone.utc).replace(
            tzinfo=None
        )
        values_list = [
            {
                "patient_id": record.patient_id,
                "study_id": record.study_id,
                "glucose_value": record.glucose_value,
                "measured_at": record.measured_at,
                "measured_at_rounded": record.measured_at_rounded,
                "created_at": current_date,
                "updated_at": current_date,
            }
            for record in records
        ]
        stmt = (
            insert(ProcessedGlucoseRoundedEntity)
            .values(values_list)
            .on_conflict_do_nothing(
                constraint="uq_processed_glucose_patient_study_rounded"
            )
            .returning(
                ProcessedGlucoseRoundedEntity.id,
                ProcessedGlucoseRoundedEntity.patient_id,
                ProcessedGlucoseRoundedEntity.study_id,
                ProcessedGlucoseRoundedEntity.glucose_value,
                ProcessedGlucoseRoundedEntity.measured_at,
                ProcessedGlucoseRoundedEntity.measured_at_rounded,
            )
        )
        try:
            with Session(get_engine()) as session:
                rows = session.execute(stmt).all()
                session.commit()

            record_by_key = {
                _batch_lookup_key(
                    r.patient_id, r.study_id, r.measured_at_rounded
                ): r
                for r in records
            }
            saved: list[GlucoseRecord] = []
            for row in rows:
                key = _batch_lookup_key(
                    row.patient_id, row.study_id, row.measured_at_rounded
                )
                original = record_by_key[key]
                saved.append(
                    GlucoseRecord(
                        id=row.id,
                        patient_id=str(row.patient_id),
                        study_id=str(row.study_id),
                        glucose_value=row.glucose_value,
                        unit=original.unit,
                        measured_at=_naive_datetime(row.measured_at),
                        measured_at_rounded=_naive_datetime(row.measured_at_rounded),
                    )
                )
            return saved
        except SQLAlchemyError as exc:
            raise GlucoseRoundedStoreUnavailable(
                "Error persisting rounded glucose records batch"
            ) from exc
