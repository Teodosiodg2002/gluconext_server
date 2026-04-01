from sqlalchemy import create_engine, select

from sqlalchemy.orm import Session

from typing import List

from infrastructure.adapter.config.database_config import DatabaseSettings
from infrastructure.adapter.out.entity.processed_glucose_entity import Base, ProcessedGlucoseRoundedEntity
from domain.model.glucose_record import GlucoseRecord
from domain.model.criteria import Criteria
from domain.repository.glucose_repository import IGlucoseRepository
from infrastructure.adapter.out.mapper.glucose_entity_mapper import GlucoseEntityMapper

engine = create_engine(DatabaseSettings().database_url)

Base.metadata.create_all(engine)

class GlucoseSqlAlchemyRepository(IGlucoseRepository):
    def fetch(self, criteria: Criteria) -> List[GlucoseRecord]:
        with Session(engine) as session:
            stmt = select(ProcessedGlucoseRoundedEntity)

            if criteria.patient_id:
                stmt = stmt.where(ProcessedGlucoseRoundedEntity.patient_id == criteria.patient_id)
            if criteria.study_id:
                stmt = stmt.where(ProcessedGlucoseRoundedEntity.study_id == criteria.study_id)
            if criteria.start_date:
                stmt = stmt.where(ProcessedGlucoseRoundedEntity.measured_at_rounded >= criteria.start_date)
            if criteria.end_date:
                stmt = stmt.where(ProcessedGlucoseRoundedEntity.measured_at_rounded <= criteria.end_date)

            rows = session.execute(stmt).scalars().all()

            return [
                GlucoseEntityMapper().to_model(row) for row in rows
            ]

    def save(self, record: GlucoseRecord):
        with Session(engine) as session:
            entity = GlucoseEntityMapper().to_entity(record)

            existing = session.execute(
                select(ProcessedGlucoseRoundedEntity).where(
                    ProcessedGlucoseRoundedEntity.patient_id == entity.patient_id,
                    ProcessedGlucoseRoundedEntity.study_id == entity.study_id,
                    ProcessedGlucoseRoundedEntity.measured_at_rounded == entity.measured_at_rounded
                )
            ).scalar_one_or_none()
            
            if not existing:
                session.add(entity)
                session.commit()
                return GlucoseEntityMapper().to_model(entity)
            else:
                return None
            