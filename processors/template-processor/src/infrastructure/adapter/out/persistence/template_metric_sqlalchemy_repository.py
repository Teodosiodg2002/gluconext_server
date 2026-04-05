import datetime
from typing import List

from sqlalchemy import create_engine, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from domain.model.criteria import Criteria
from domain.model.template_metric_record import TemplateMetricRecord
from domain.repository.template_metric_repository import ITemplateMetricRepository
from infrastructure.adapter.config.database_config import DatabaseSettings
from infrastructure.adapter.out.entity.processed_template_metric_entity import (
    Base,
    ProcessedTemplateMetricEntity,
)
from infrastructure.adapter.out.mapper.template_metric_entity_mapper import (
    TemplateMetricEntityMapper,
)

engine = create_engine(DatabaseSettings().database_url)

Base.metadata.create_all(engine)


class TemplateMetricSqlAlchemyRepository(ITemplateMetricRepository):
    def fetch(self, criteria: Criteria) -> List[TemplateMetricRecord]:
        with Session(engine) as session:
            stmt = select(ProcessedTemplateMetricEntity)

            if criteria.patient_id:
                stmt = stmt.where(
                    ProcessedTemplateMetricEntity.patient_id == criteria.patient_id
                )
            if criteria.study_id:
                stmt = stmt.where(
                    ProcessedTemplateMetricEntity.study_id == criteria.study_id
                )
            if criteria.start_date:
                stmt = stmt.where(
                    ProcessedTemplateMetricEntity.measured_at >= criteria.start_date
                )
            if criteria.end_date:
                stmt = stmt.where(
                    ProcessedTemplateMetricEntity.measured_at <= criteria.end_date
                )

            rows = session.execute(stmt).scalars().all()
            return [TemplateMetricEntityMapper().to_model(row) for row in rows]

    def save(self, record: TemplateMetricRecord):
        processed_at = record.processed_at
        if processed_at is None:
            processed_at = datetime.datetime.now(datetime.timezone.utc).replace(
                tzinfo=None
            )
        stmt = (
            insert(ProcessedTemplateMetricEntity)
            .values(
                patient_id=record.patient_id,
                study_id=record.study_id,
                measure_value=record.measure_value,
                measured_at=record.measured_at,
                processed_at=processed_at,
            )
            .on_conflict_do_nothing(
                constraint="uq_processed_template_metric_natural"
            )
        )
        with Session(engine) as session:
            session.execute(stmt)
            session.commit()
