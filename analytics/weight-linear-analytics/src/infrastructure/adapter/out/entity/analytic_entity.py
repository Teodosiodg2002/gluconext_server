import datetime

from sqlalchemy import Column, String, Float, DateTime, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


def _utc_naive_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


class AnalyticEntity(Base):
    __tablename__ = "glucose_weight_linear_analytics"
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    study_id = Column(String)
    patient_id = Column(String)
    predicted_value = Column(Float)
    predicted_at = Column(DateTime(timezone=False), primary_key=True)
    created_at = Column(DateTime(timezone=False), default=_utc_naive_now)
    updated_at = Column(DateTime(timezone=False), default=_utc_naive_now)

    def __repr__(self):
        return f"AnalyticEntity(id={self.id}, study_id={self.study_id}, patient_id={self.patient_id}, predicted_value={self.predicted_value}, predicted_at={self.predicted_at}, created_at={self.created_at}, updated_at={self.updated_at})"
