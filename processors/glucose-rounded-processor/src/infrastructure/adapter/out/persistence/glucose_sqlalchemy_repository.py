import datetime
from typing import List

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

                rows = session.execute(stmt).scalars().all()

                return [GlucoseEntityMapper().to_model(row) for row in rows]
        except SQLAlchemyError as exc:
            raise GlucoseRoundedStoreUnavailable(
                "Error querying rounded glucose records"
            ) from exc

    def save(self, record: GlucoseRecord) -> GlucoseRecord | None:
        current_date = datetime.datetime.now(datetime.timezone.utc).replace(
            tzinfo=None
        )
        stmt = (
            insert(ProcessedGlucoseRoundedEntity)
            .values(
                patient_id=record.patient_id,
                study_id=record.study_id,
                glucose_value=record.glucose_value,
                measured_at=record.measured_at,
                measured_at_rounded=record.measured_at_rounded,
                created_at=current_date,
                updated_at=current_date,
            )
            .on_conflict_do_nothing(
                constraint="uq_processed_glucose_patient_study_rounded"
            )
        )
        try:
            with Session(get_engine()) as session:
                new_id = session.execute(
                    stmt.returning(ProcessedGlucoseRoundedEntity.id)
                ).scalar_one_or_none()
                session.commit()
            if new_id is None:
                return None
            return GlucoseRecord(
                id=new_id,
                patient_id=record.patient_id,
                study_id=record.study_id,
                glucose_value=record.glucose_value,
                unit=record.unit,
                measured_at=record.measured_at,
                measured_at_rounded=record.measured_at_rounded,
            )
        except SQLAlchemyError as exc:
            raise GlucoseRoundedStoreUnavailable(
                "Error persisting rounded glucose record"
            ) from exc
