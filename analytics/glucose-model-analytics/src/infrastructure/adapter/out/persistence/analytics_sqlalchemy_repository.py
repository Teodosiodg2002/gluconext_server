# TFM (US #7, tarea #11): como en glucose-weight-linear-analytics, con el nombre del modelo.
# Busca por la hora en que se calculó, como la media: así la predicción sale en la web al momento.
import datetime

from sqlalchemy import create_engine, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from domain.exceptions.analytics_store_unavailable import AnalyticsStoreUnavailable
from domain.model.analytic_record import AnalyticRecord
from domain.model.criteria import Criteria
from domain.repository.analytics_repository import IAnalyticsRepository
from infrastructure.adapter.out.config.database_config import DatabaseConfig
from infrastructure.adapter.out.entity.analytic_entity import Base, AnalyticEntity
from infrastructure.adapter.out.mapper.analytic_entity_mapper import AnalyticEntityMapper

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


class AnalyticsSqlAlchemyRepository(IAnalyticsRepository):
    def fetch(self, criteria: Criteria) -> list[AnalyticRecord]:
        try:
            with Session(get_engine()) as session:
                stmt = select(AnalyticEntity)

                if criteria.patient_id:
                    stmt = stmt.where(AnalyticEntity.patient_id == criteria.patient_id)
                if criteria.study_id:
                    stmt = stmt.where(AnalyticEntity.study_id == criteria.study_id)
                if criteria.start_date:
                    stmt = stmt.where(AnalyticEntity.created_at >= criteria.start_date)
                if criteria.end_date:
                    stmt = stmt.where(AnalyticEntity.created_at <= criteria.end_date)

                rows = session.execute(stmt).scalars().all()
                return [AnalyticEntityMapper().to_model(row) for row in rows]
        except SQLAlchemyError as exc:
            raise AnalyticsStoreUnavailable(
                "Error fetching glucose-model analytics records"
            ) from exc

    def save_batch(self, records: list[AnalyticRecord]) -> list[AnalyticRecord]:
        if not records:
            return []

        current_date = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        values_list = [
            {
                "study_id": record.study_id,
                "patient_id": record.patient_id,
                "predicted_value": record.predicted_value,
                "model_name": record.model_name,
                "predicted_at": record.predicted_at,
                "created_at": current_date,
                "updated_at": current_date,
            }
            for record in records
        ]
        stmt = (
            insert(AnalyticEntity)
            .values(values_list)
            .on_conflict_do_nothing(constraint="uq_glucose_model_analytics")
            .returning(
                AnalyticEntity.id,
                AnalyticEntity.study_id,
                AnalyticEntity.patient_id,
                AnalyticEntity.predicted_value,
                AnalyticEntity.model_name,
                AnalyticEntity.predicted_at,
            )
        )
        try:
            with Session(get_engine()) as session:
                rows = session.execute(stmt).all()
                session.commit()
            return [
                AnalyticRecord(
                    id=row.id,
                    study_id=row.study_id,
                    patient_id=row.patient_id,
                    predicted_value=row.predicted_value,
                    model_name=row.model_name,
                    predicted_at=row.predicted_at,
                )
                for row in rows
            ]
        except SQLAlchemyError as exc:
            raise AnalyticsStoreUnavailable(
                "Error persisting glucose-model analytics records batch"
            ) from exc
