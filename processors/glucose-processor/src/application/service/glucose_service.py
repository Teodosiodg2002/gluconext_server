from typing import List

from domain.model.criteria import Criteria
from domain.model.glucose_record import GlucoseRecord
from domain.repository.glucose_repository import IGlucoseRepository


class GlucoseService:
    def __init__(self, repository: IGlucoseRepository):
        self.repository = repository

    def get_glucose_data(self, criteria: Criteria) -> List[GlucoseRecord]:
        records = self.repository.fetch(criteria)
        return records

    def save_glucose_data(self, record: GlucoseRecord):
        self.repository.save(record)
        return record
