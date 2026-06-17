import datetime
from typing import List

from sqlalchemy import create_engine, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from uvicorn.main import logger

from domain.exceptions.step_store_unavailable import StepStoreUnavailable
from domain.model.criteria import Criteria
from domain.model.step_record import StepRecord
from domain.repository.step_repository import IStepRepository
from infrastructure.adapter.out.config.database_config import DatabaseConfig
from infrastructure.adapter.out.entity.processed_step_entity import (
    Base,
    ProcessedStepEntity,
)
from infrastructure.adapter.out.mapper.step_entity_mapper import StepEntityMapper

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


class StepSqlAlchemyRepository(IStepRepository):
    def fetch(self, criteria: Criteria) -> List[StepRecord]:
        try:
            with Session(get_engine()) as session:
                stmt = select(ProcessedStepEntity)

                if criteria.patient_id:
                    stmt = stmt.where(ProcessedStepEntity.patient_id == criteria.patient_id)
                if criteria.study_id:
                    stmt = stmt.where(ProcessedStepEntity.study_id == criteria.study_id)
                if criteria.start_date:
                    stmt = stmt.where(ProcessedStepEntity.measured_at >= criteria.start_date)
                if criteria.end_date:
                    stmt = stmt.where(ProcessedStepEntity.measured_at <= criteria.end_date)

                rows = session.execute(stmt).scalars().all()
                return [StepEntityMapper().to_model(row) for row in rows]
        except SQLAlchemyError as exc:
            raise StepStoreUnavailable(
                "Error querying processed step records"
            ) from exc

    def save(self, record: StepRecord) -> StepRecord | None:
        saved = self.save_batch([record])
        return saved[0] if saved else None

    def save_batch(self, records: list[StepRecord]) -> list[StepRecord]:
        if not records:
            return []

        current_date = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        values_list = [
            {
                "patient_id": record.patient_id,
                "study_id": record.study_id,
                "step_count": record.step_count,
                "measured_at": record.measured_at,
                "created_at": current_date,
                "updated_at": current_date,
            }
            for record in records
        ]
        stmt = (
            insert(ProcessedStepEntity)
            .values(values_list)
            .on_conflict_do_nothing(constraint="uq_processed_step_natural")
        )
        try:
            with Session(get_engine()) as session:
                session.execute(stmt)
                session.commit()
            return records
        except SQLAlchemyError as exc:
            logger.error("Error persisting processed step records batch: %s", exc)
            raise StepStoreUnavailable(
                "Error persisting processed step records batch"
            ) from exc
