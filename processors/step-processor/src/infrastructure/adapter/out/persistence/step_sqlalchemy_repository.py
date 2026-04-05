import datetime
from typing import List

from sqlalchemy import create_engine, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from domain.model.criteria import Criteria
from domain.model.step_record import StepRecord
from domain.repository.step_repository import IStepRepository
from infrastructure.adapter.config.database_config import DatabaseSettings
from infrastructure.adapter.out.entity.processed_step_entity import (
    Base,
    ProcessedStepEntity,
)
from infrastructure.adapter.out.mapper.step_entity_mapper import StepEntityMapper

engine = create_engine(DatabaseSettings().database_url)

Base.metadata.create_all(engine)


class StepSqlAlchemyRepository(IStepRepository):
    def fetch(self, criteria: Criteria) -> List[StepRecord]:
        with Session(engine) as session:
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

    def save(self, record: StepRecord):
        processed_at = record.processed_at
        if processed_at is None:
            processed_at = datetime.datetime.now(datetime.timezone.utc).replace(
                tzinfo=None
            )
        stmt = (
            insert(ProcessedStepEntity)
            .values(
                patient_id=record.patient_id,
                study_id=record.study_id,
                step_count=record.step_count,
                measured_at=record.measured_at,
                processed_at=processed_at,
            )
            .on_conflict_do_nothing(constraint="uq_processed_step_natural")
        )
        with Session(engine) as session:
            session.execute(stmt)
            session.commit()
