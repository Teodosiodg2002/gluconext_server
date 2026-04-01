from sqlalchemy import create_engine, desc
from sqlalchemy.orm import Session
from sqlalchemy import select

from domain.model.criteria import Criteria
from domain.model.recommendation_record import RecommendationRecord
from domain.repository.recommendation_repository import IRecommendationRepository
from infrastructure.adapter.config.database_settings import DatabaseSettings
from infrastructure.adapter.out.entity.recommendation_entity import Base, RecommendationEntity
from infrastructure.adapter.out.mapper.recommendation_entity_mapper import RecommendationEntityMapper

engine = create_engine(DatabaseSettings().database_url)
Base.metadata.create_all(engine)


class RecommendationSqlAlchemyRepository(IRecommendationRepository):
    def save(self, record: RecommendationRecord) -> RecommendationRecord | None:
        with Session(engine) as session:
            entity = RecommendationEntityMapper().to_entity(record)
            session.add(entity)
            session.commit()
            session.refresh(entity)
            return RecommendationEntityMapper().to_model(entity)

    def find_latest(self, study_id: str, patient_id: str) -> RecommendationRecord | None:
        with Session(engine) as session:
            stmt = (
                select(RecommendationEntity)
                .where(RecommendationEntity.study_id == study_id)
                .where(RecommendationEntity.patient_id == patient_id)
                .order_by(desc(RecommendationEntity.created_at))
                .limit(1)
            )
            entity = session.scalars(stmt).first()
            return RecommendationEntityMapper().to_model(entity) if entity else None


    def fetch(self, criteria: Criteria) -> list[RecommendationRecord]:
        with Session(engine) as session:
            stmt = select(RecommendationEntity)
            
            if(criteria.patient_id):
                stmt = stmt.filter(RecommendationEntity.patient_id == criteria.patient_id)

            if(criteria.study_id):
                stmt = stmt.filter(RecommendationEntity.study_id == criteria.study_id)

            if(criteria.start_date):
                stmt = stmt.filter(RecommendationEntity.created_at >= criteria.start_date)

            if(criteria.end_date):
                stmt = stmt.filter(RecommendationEntity.created_at <= criteria.end_date)

            rows = session.execute(stmt).scalars().all()

            return [RecommendationEntityMapper().to_model(row) for row in rows]