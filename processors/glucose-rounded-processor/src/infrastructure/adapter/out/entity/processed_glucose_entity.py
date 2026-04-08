import datetime

from sqlalchemy import Column, String, Float, DateTime, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


def _utc_naive_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


class ProcessedGlucoseRoundedEntity(Base):
    __tablename__ = "processed_glucose_rounded"
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    measured_at_rounded = Column(DateTime(timezone=False), primary_key=True)
    patient_id = Column(String)
    study_id = Column(String)
    glucose_value = Column(Float)
    measured_at = Column(DateTime(timezone=False))
    created_at = Column(DateTime(timezone=False), default=_utc_naive_now)
    updated_at = Column(DateTime(timezone=False), default=_utc_naive_now)

    def __repr__(self):
        return f"ProcessedGlucoseRounded(id={self.id}, patient_id={self.patient_id}, study_id={self.study_id}, glucose_value={self.glucose_value}, measured_at={self.measured_at}, measured_at_rounded={self.measured_at_rounded}, created_at={self.created_at}, updated_at={self.updated_at})"
