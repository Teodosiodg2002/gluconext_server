import datetime

from sqlalchemy import Column, String, Float, DateTime, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


def _utc_naive_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


class RecommendationEntity(Base):
    __tablename__ = "recommendations"
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    study_id = Column(UUID(as_uuid=True), nullable=False)
    patient_id = Column(UUID(as_uuid=True), nullable=False)
    analytic_id = Column(UUID(as_uuid=True), nullable=True)
    predicted_value = Column(Float, nullable=False)
    recommendation_text = Column(String(1024), nullable=False)
    created_at = Column(DateTime(timezone=False), default=_utc_naive_now)
    updated_at = Column(DateTime(timezone=False), default=_utc_naive_now, onupdate=_utc_naive_now)
