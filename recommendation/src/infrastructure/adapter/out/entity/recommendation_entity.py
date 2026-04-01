import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


def _utc_naive_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


class RecommendationEntity(Base):
    __tablename__ = "recommendations"
    id = Column(Integer, primary_key=True, autoincrement=True)
    study_id = Column(String(255), nullable=False)
    patient_id = Column(String(255), nullable=False)
    analytic_id = Column(Integer, nullable=True)
    predicted_value = Column(Float, nullable=False)
    recommendation_text = Column(String(1024), nullable=False)
    created_at = Column(DateTime(timezone=False), default=_utc_naive_now)
