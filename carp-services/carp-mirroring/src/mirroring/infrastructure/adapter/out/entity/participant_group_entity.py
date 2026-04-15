from sqlalchemy import Column, Integer
from sqlalchemy.dialects.postgresql import JSONB

from mirroring.infrastructure.adapter.out.entity.carp_entity_base import CarpEntityBase


class ParticipantGroupEntity(CarpEntityBase):
    __tablename__ = "participant_groups"

    id = Column(Integer, primary_key=True)
    snapshot = Column(JSONB)
