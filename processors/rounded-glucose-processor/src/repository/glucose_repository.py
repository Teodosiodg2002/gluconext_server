import datetime
from sqlalchemy import create_engine, select

from typing import List

from sqlalchemy.orm import Session
from config.database_settings import DatabaseSettings
from domain.criteria import Criteria
from domain.glucose import GlucoseRecord
from repository.models.processed_glucose import Base, ProcessedGlucoseRounded

engine = create_engine(DatabaseSettings().database_url)

Base.metadata.create_all(engine)

class GlucoseRepository:
    def fetch(self, criteria: Criteria) -> List[GlucoseRecord]:
        with Session(engine) as session:
            stmt = select(ProcessedGlucoseRounded)

            if criteria.patient_id:
                stmt = stmt.where(ProcessedGlucoseRounded.patient_id == criteria.patient_id)
            if criteria.study_id:
                stmt = stmt.where(ProcessedGlucoseRounded.study_id == criteria.study_id)
            if criteria.start_date:
                stmt = stmt.where(ProcessedGlucoseRounded.measured_at >= criteria.start_date)
            if criteria.end_date:
                stmt = stmt.where(ProcessedGlucoseRounded.measured_at <= criteria.end_date)

            rows = session.execute(stmt).scalars().all()

            return [
                GlucoseRecord(row.patient_id, row.study_id, row.glucose_value, row.measured_at) for row in rows
            ]

    def save(self, record: GlucoseRecord):
        with Session(engine) as session:
            session.add(ProcessedGlucoseRounded(
                patient_id=record.patient_id,
                study_id=record.study_id,
                glucose_value=record.glucose_value,
                measured_at=record.measured_at,
                measured_at_rounded=record.measured_at_rounded,
                processed_at=record.processed_at
            ))
            session.commit()