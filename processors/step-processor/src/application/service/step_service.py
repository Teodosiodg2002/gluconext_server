from typing import List

from domain.model.criteria import Criteria
from domain.model.step_record import StepRecord
from domain.repository.step_repository import IStepRepository


class StepService:
    def __init__(self, repository: IStepRepository):
        self.repository = repository

    def get_step_data(self, criteria: Criteria) -> List[StepRecord]:
        return self.repository.fetch(criteria)

    def save_step_data(self, record: StepRecord):
        self.repository.save(record)
        return record
