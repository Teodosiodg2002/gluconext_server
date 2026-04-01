from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session


from domain.model.analytic_record import AnalyticRecord
from domain.model.criteria import Criteria

from infrastructure.adapter.config.database_settings import DatabaseSettings
from domain.repository.analytics_repository import IAnalyticsRepository
from infrastructure.adapter.out.entity.analytic_entity import Base, AnalyticEntity
from infrastructure.adapter.out.mapper.analytic_entity_mapper import AnalyticEntityMapper

engine = create_engine(DatabaseSettings().database_url)
Base.metadata.create_all(engine)

class AnalyticsSqlAlchemyRepository(IAnalyticsRepository):
    def fetch(self, criteria: Criteria) -> list[AnalyticRecord]:
        with Session(engine) as session:
            stmt = select(AnalyticEntity)

            if(criteria.patient_id):
                stmt = stmt.filter(AnalyticEntity.patient_id == criteria.patient_id)

            if(criteria.study_id):
                stmt = stmt.filter(AnalyticEntity.study_id == criteria.study_id)

            if(criteria.start_date):
                stmt = stmt.filter(AnalyticEntity.predicted_at >= criteria.start_date)

            if(criteria.end_date):
                stmt = stmt.filter(AnalyticEntity.predicted_at <= criteria.end_date)

            rows = session.execute(stmt).scalars().all()

            return [AnalyticEntityMapper().to_model(row) for row in rows]
    def save(self, record: AnalyticRecord) -> AnalyticRecord | None:
        with Session(engine) as session:
            entity = AnalyticEntityMapper().to_entity(record)
            session.add(entity)
            session.commit()
            return AnalyticEntityMapper().to_model(entity)