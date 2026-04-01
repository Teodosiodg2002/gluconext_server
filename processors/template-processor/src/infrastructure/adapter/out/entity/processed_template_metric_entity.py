import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


def _utc_naive_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


class ProcessedTemplateMetricEntity(Base):
    __tablename__ = "processed_template_metric"

    id = Column(Integer, primary_key=True)
    patient_id = Column(String)
    study_id = Column(String)
    measure_value = Column(Float)
    measured_at = Column(DateTime(timezone=False))
    processed_at = Column(DateTime(timezone=False), default=_utc_naive_now)
