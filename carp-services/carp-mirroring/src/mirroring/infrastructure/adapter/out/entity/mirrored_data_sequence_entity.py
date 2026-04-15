import datetime

from sqlalchemy import BigInteger, Column, DateTime, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


def _utc_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


class MirroredDataSequenceEntity(Base):
    """Tabla `mirroring_data_sequence` (checkpoint / filas ya reflejadas)."""

    __tablename__ = "mirroring_data_sequence"

    sequence_id = Column(BigInteger, primary_key=True)
    patient_id = Column(Text)
    study_id = Column(Text)
    snapshot = Column(JSONB, nullable=False)
    received_by_carp_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
