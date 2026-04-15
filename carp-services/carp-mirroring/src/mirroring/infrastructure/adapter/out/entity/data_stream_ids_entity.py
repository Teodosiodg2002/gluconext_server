from sqlalchemy import Column, Integer, String

from mirroring.infrastructure.adapter.out.entity.carp_entity_base import CarpEntityBase


class DataStreamIdsEntity(CarpEntityBase):
    __tablename__ = "data_stream_ids"

    id = Column(Integer, primary_key=True)
    study_deployment_id = Column(String)
