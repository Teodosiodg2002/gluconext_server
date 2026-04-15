from typing import List

from domain.model.criteria import Criteria
from domain.model.glucose_record import GlucoseRecord
from domain.repository.glucose_repository import IGlucoseRepository
from application.service.processed_glucose_event_publisher_service import IProcessedGlucoseEventPublisherService


class GlucoseService:
    def __init__(self, repository: IGlucoseRepository, event_publisher: IProcessedGlucoseEventPublisherService):
        self.repository = repository
        self.event_publisher = event_publisher
        
    def get_glucose_data(self, criteria: Criteria) -> List[GlucoseRecord]:
        records = self.repository.fetch(criteria)
        return records

    def save_glucose_data(self, record: GlucoseRecord):
        saved = self.repository.save(record)
        if saved is not None:
            self.event_publisher.publish(saved)
        return record
