from typing import List

from domain.model.criteria import Criteria
from domain.model.step_record import StepRecord
from domain.repository.step_repository import IStepRepository
from application.service.processed_step_event_publisher_service import IProcessedStepEventPublisherService

class StepService:
    def __init__(self, repository: IStepRepository, event_publisher: IProcessedStepEventPublisherService):
        self.repository = repository
        self.event_publisher = event_publisher

    def get_step_data(self, criteria: Criteria) -> List[StepRecord]:
        return self.repository.fetch(criteria)

    def save_step_data(self, record: StepRecord):
        self.save_step_data_batch([record])
        return record

    def save_step_data_batch(self, records: list[StepRecord]) -> None:
        if not records:
            return
        saved_records = self.repository.save_batch(records)
        for saved in saved_records:
            self.event_publisher.publish(saved)
