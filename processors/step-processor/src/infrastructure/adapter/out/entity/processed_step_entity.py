import datetime

from sqlalchemy import Column, String, Integer, DateTime, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


def _utc_naive_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


class ProcessedStepEntity(Base):
    __tablename__ = "processed_step"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    patient_id = Column(String)
    study_id = Column(String)
    step_count = Column(Integer)
    measured_at = Column(DateTime(timezone=False), primary_key=True)
    created_at = Column(DateTime(timezone=False), default=_utc_naive_now)
    updated_at = Column(DateTime(timezone=False), default=_utc_naive_now)
