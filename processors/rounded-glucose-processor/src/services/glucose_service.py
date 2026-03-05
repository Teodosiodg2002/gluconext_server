import datetime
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

    def get_glucose_data(self, criteria: Criteria) -> List[GlucoseRecord]:
        records = self.repository.fetch(criteria)
        return records

    def save_glucose_data(self, record: GlucoseRecord):
        record = self.round_glucose_data(record)
        self.repository.save(record)
        return record

    def round_glucose_data(self, record: GlucoseRecord) -> GlucoseRecord:
        minutes_rounded = round(record.measured_at.minute / 15) * 15
        if minutes_rounded == 60:
            record.measured_at_rounded = (record.measured_at.replace(minute=0, second=0, microsecond=0)
                                         + datetime.timedelta(hours=1))
        else:
            record.measured_at_rounded = record.measured_at.replace(
                minute=int(minutes_rounded), second=0, microsecond=0
            )
        return record