# TFM (US #7, tarea #11): como en glucose-weight-linear-analytics, con el nombre del modelo y su propia tabla.
import datetime

from sqlalchemy import Column, String, Float, DateTime, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base
Base = declarative_base()


def _utc_naive_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


class AnalyticEntity(Base):
    __tablename__ = "glucose_model_analytics"
    __table_args__ = (
        UniqueConstraint("patient_id", "study_id", "predicted_at", name="uq_glucose_model_analytics"),
    )
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    study_id = Column(String)
    patient_id = Column(String)
    predicted_value = Column(Float)
    model_name = Column(String, nullable=False)
    predicted_at = Column(DateTime(timezone=False), primary_key=True)
    created_at = Column(DateTime(timezone=False), default=_utc_naive_now)
    updated_at = Column(DateTime(timezone=False), default=_utc_naive_now)

    def __repr__(self):
        return f"AnalyticEntity(id={self.id}, study_id={self.study_id}, patient_id={self.patient_id}, predicted_value={self.predicted_value}, model_name={self.model_name}, predicted_at={self.predicted_at}, created_at={self.created_at}, updated_at={self.updated_at})"
