import datetime
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from typing import List

from domain.model.criteria import Criteria
from domain.model.glucose_record import GlucoseRecord
from domain.repository.glucose_repository import IGlucoseRepository
from infrastructure.adapter.config.database_config import DatabaseSettings
from infrastructure.adapter.out.entity.processed_glucose_entity import (
    Base,
    ProcessedGlucoseEntity,
)
from infrastructure.adapter.out.mapper.glucose_entity_mapper import (
    GlucoseEntityMapper,
)

engine = create_engine(DatabaseSettings().database_url)

Base.metadata.create_all(engine)


class GlucoseSqlAlchemyRepository(IGlucoseRepository):
    def fetch(self, criteria: Criteria) -> List[GlucoseRecord]:
        with Session(engine) as session:
            stmt = select(ProcessedGlucoseEntity)
            
            print(criteria.patient_id)
            print(criteria.study_id)
            print(criteria.start_date)
            print(criteria.end_date)
            
            if criteria.patient_id:
                stmt = stmt.where(
                    ProcessedGlucoseEntity.patient_id == criteria.patient_id
                )
            if criteria.study_id:
                stmt = stmt.where(
                    ProcessedGlucoseEntity.study_id == criteria.study_id
                )
            if criteria.start_date:
                stmt = stmt.where(
                    ProcessedGlucoseEntity.measured_at >= criteria.start_date
                )
            if criteria.end_date:
                stmt = stmt.where(
                    ProcessedGlucoseEntity.measured_at <= criteria.end_date
                )

            rows = session.execute(stmt).scalars().all()

            print(rows)
            print(len(rows))

            return [GlucoseEntityMapper().to_model(row) for row in rows]

    def save(self, record: GlucoseRecord):
        with Session(engine) as session:
            entity = GlucoseEntityMapper().to_entity(record)
            if entity.processed_at is None:
                entity.processed_at = datetime.datetime.now(
                    datetime.timezone.utc
                ).replace(tzinfo=None)
            session.add(entity)
            session.commit()
