from sqlalchemy import create_engine, desc
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from domain.exceptions.recommendation_store_unavailable import (
    RecommendationStoreUnavailable,
)
from domain.model.criteria import Criteria
from domain.model.recommendation_record import RecommendationRecord
from domain.repository.recommendation_repository import IRecommendationRepository
from infrastructure.adapter.out.config.database_config import DatabaseConfig
from infrastructure.adapter.out.entity.recommendation_entity import Base, RecommendationEntity
from infrastructure.adapter.out.mapper.recommendation_entity_mapper import RecommendationEntityMapper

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


class RecommendationSqlAlchemyRepository(IRecommendationRepository):
    def save(self, record: RecommendationRecord) -> RecommendationRecord | None:
        try:
            with Session(get_engine()) as session:
                entity = RecommendationEntityMapper().to_entity(record)
                session.add(entity)
                session.commit()
                session.refresh(entity)
                return RecommendationEntityMapper().to_model(entity)
        except SQLAlchemyError as exc:
            raise RecommendationStoreUnavailable(
                "Error persisting recommendation"
            ) from exc

    def find_latest(self, criteria: Criteria) -> RecommendationRecord | None:

        try:
            with Session(get_engine()) as session:
                stmt = select(RecommendationEntity)

                if criteria.patient_id:
                    stmt = stmt.where(RecommendationEntity.patient_id == criteria.patient_id)
                if criteria.study_id:
                    stmt = stmt.where(RecommendationEntity.study_id == criteria.study_id)
                if criteria.start_date:
                    stmt = stmt.where(RecommendationEntity.created_at >= criteria.start_date)
                if criteria.end_date:
                    stmt = stmt.where(RecommendationEntity.created_at <= criteria.end_date)

                stmt = stmt.order_by(desc(RecommendationEntity.created_at)).limit(1)

                entity = session.scalars(stmt).first()
                return RecommendationEntityMapper().to_model(entity) if entity else None
        except SQLAlchemyError as exc:
            raise RecommendationStoreUnavailable(
                "Error fetching latest recommendation"
            ) from exc

    def fetch(self, criteria: Criteria) -> list[RecommendationRecord]:
        try:
            with Session(get_engine()) as session:
                stmt = select(RecommendationEntity)

                if criteria.patient_id:
                    stmt = stmt.where(RecommendationEntity.patient_id == criteria.patient_id)
                if criteria.study_id:
                    stmt = stmt.where(RecommendationEntity.study_id == criteria.study_id)
                if criteria.start_date:
                    stmt = stmt.where(RecommendationEntity.created_at >= criteria.start_date)
                if criteria.end_date:
                    stmt = stmt.where(RecommendationEntity.created_at <= criteria.end_date)

                rows = session.execute(stmt).scalars().all()
                return [RecommendationEntityMapper().to_model(row) for row in rows]
        except SQLAlchemyError as exc:
            raise RecommendationStoreUnavailable(
                "Error fetching recommendations"
            ) from exc
