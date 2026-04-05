import datetime

from sqlalchemy import Column, String, Float, DateTime, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


def _utc_naive_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


class AnalyticEntity(Base):
    __tablename__ = "analytics"
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    predicted_at = Column(DateTime(timezone=False), primary_key=True, default=_utc_naive_now)
    study_id = Column(String)
    patient_id = Column(String)
    predicted_value = Column(Float)
    processed_at = Column(DateTime(timezone=False), default=_utc_naive_now)

    def __repr__(self):
        return f"AnalyticEntity(id={self.id}, study_id={self.study_id}, patient_id={self.patient_id}, predicted_value={self.predicted_value}, processed_at={self.processed_at}, predicted_at={self.predicted_at})"
