from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.dialects.postgresql import JSONB

from mirroring.infrastructure.adapter.out.entity.carp_entity_base import CarpEntityBase


class DataStreamSequenceEntity(CarpEntityBase):
    __tablename__ = "data_stream_sequence"

    id = Column(Integer, primary_key=True)
    created_by = Column(String)
    data_stream_id = Column(Integer)
    snapshot = Column(JSONB)
    created_at = Column(DateTime(timezone=False))
