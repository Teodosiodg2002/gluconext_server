import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


def _utc_naive_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


class AnalyticEntity(Base):
    __tablename__ = "analytics"
    id = Column(Integer, primary_key=True)
    study_id = Column(String)
    patient_id = Column(String)
    predicted_value = Column(Float)
    processed_at = Column(DateTime(timezone=False), default=_utc_naive_now)
    predicted_at = Column(DateTime(timezone=False), default=_utc_naive_now)

    def __repr__(self):
        return f"AnalyticEntity(id={self.id}, study_id={self.study_id}, patient_id={self.patient_id}, predicted_value={self.predicted_value}, processed_at={self.processed_at}, predicted_at={self.predicted_at})"