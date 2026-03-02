from typing import List

from fastapi import Depends
from domain.criteria import Criteria
from domain.glucose import GlucoseRecord
from repository.glucose_repository import GlucoseRepository

def get_glucose_repository() -> GlucoseRepository:
    return GlucoseRepository()

class GlucoseService:
    def __init__(self, repository: GlucoseRepository = Depends(get_glucose_repository)):
        self.repository = repository

    def get_glucose_data(self, criteria: Criteria) -> List[dict]:
        records = self.repository.fetch(criteria)
        return [record.to_dict() for record in records]

    def save_glucose_data(self, record: GlucoseRecord):
        self.repository.save(record)
        return record.to_dict()