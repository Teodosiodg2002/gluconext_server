import datetime
from typing import List

from sqlalchemy import create_engine, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from domain.exceptions.glucose_store_unavailable import GlucoseStoreUnavailable
from domain.model.criteria import Criteria
from domain.model.glucose_record import GlucoseRecord
from domain.repository.glucose_repository import IGlucoseRepository
from infrastructure.adapter.out.config.database_config import DatabaseConfig
from infrastructure.adapter.out.entity.processed_glucose_entity import (
    Base,
    ProcessedGlucoseEntity,
)
from infrastructure.adapter.out.mapper.glucose_entity_mapper import (
    GlucoseEntityMapper,
)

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
                stmt = select(ProcessedGlucoseEntity)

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

                stmt = stmt.order_by(ProcessedGlucoseEntity.measured_at.desc())
                if criteria.limit is not None:
                    stmt = stmt.limit(criteria.limit)

                rows = session.execute(stmt).scalars().all()

                return [GlucoseEntityMapper().to_model(row) for row in rows]
        except SQLAlchemyError as exc:
            raise GlucoseStoreUnavailable(
                "Error fetching processed glucose records"
            ) from exc

    def save(self, record: GlucoseRecord) -> GlucoseRecord | None:
        saved = self.save_batch([record])
        return saved[0] if saved else None

    def save_batch(self, records: list[GlucoseRecord]) -> list[GlucoseRecord]:
        if not records:
            return []

        current_date = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        values_list = [
            {
                "patient_id": record.patient_id,
                "study_id": record.study_id,
                "glucose_value": record.glucose_value,
                "unit": record.unit,  # TFM (US #2, tarea #4): la unidad ya no se pierde
                "measured_at": record.measured_at,
                "created_at": current_date,
                "updated_at": current_date,
            }
            for record in records
        ]
        stmt = (
            insert(ProcessedGlucoseEntity)
            .values(values_list)
            .on_conflict_do_nothing(constraint="uq_processed_glucose_natural")
        )
        try:
            with Session(get_engine()) as session:
                session.execute(stmt)
                session.commit()
            return records
        except SQLAlchemyError as exc:
            raise GlucoseStoreUnavailable(
                "Error persisting processed glucose records batch"
            ) from exc
