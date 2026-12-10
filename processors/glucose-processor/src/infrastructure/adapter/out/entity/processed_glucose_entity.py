import datetime

from sqlalchemy import Column, String, Float, DateTime, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base
Base = declarative_base()


def _utc_naive_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


class ProcessedGlucoseEntity(Base):
    __tablename__ = "processed_glucose"
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    measured_at = Column(DateTime(timezone=False), primary_key=True)
    patient_id = Column(String)
    study_id = Column(String)
    glucose_value = Column(Float)
    unit = Column(String)  # TFM (US #2, tarea #4): NULL en las filas anteriores a la US #2
    created_at = Column(DateTime(timezone=False), default=_utc_naive_now)
    updated_at = Column(DateTime(timezone=False), default=_utc_naive_now)
 
    def __repr__(self):
        return f"ProcessedGlucose(id={self.id}, patient_id={self.patient_id}, study_id={self.study_id}, glucose_value={self.glucose_value}, measured_at={self.measured_at}, processed_at={self.processed_at})"
