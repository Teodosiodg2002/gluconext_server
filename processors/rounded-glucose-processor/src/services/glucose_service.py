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
        total_seconds = (record.measured_at.minute * 60 + record.measured_at.second
                        + record.measured_at.microsecond / 1_000_000)
        quarter_hour_seconds = 900  # 15 min
        rounded_seconds = round(total_seconds / quarter_hour_seconds) * quarter_hour_seconds
        base_time = record.measured_at.replace(minute=0, second=0, microsecond=0)
        if rounded_seconds >= 3600:
            record.measured_at_rounded = base_time + datetime.timedelta(hours=1)
        else:
            record.measured_at_rounded = base_time + datetime.timedelta(seconds=int(rounded_seconds))
        return record