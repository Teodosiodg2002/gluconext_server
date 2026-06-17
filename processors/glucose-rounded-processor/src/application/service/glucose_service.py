import datetime
from typing import List

from application.service.processed_glucose_event_publisher_service import (
    IProcessedGlucoseEventPublisherService,
)
from domain.model.criteria import Criteria
from domain.model.glucose_record import GlucoseRecord
from domain.repository.glucose_repository import IGlucoseRepository
from domain.utils.constants import QUARTER_HOUR_SECONDS, SECONDS_PER_HOUR


class GlucoseService:
    def __init__(
        self,
        repository: IGlucoseRepository,
        event_publisher: IProcessedGlucoseEventPublisherService,
    ):
        self.repository = repository
        self.event_publisher = event_publisher

    def get_glucose_data(self, criteria: Criteria) -> List[GlucoseRecord]:
        records = self.repository.fetch(criteria)
        return records

    def save_glucose_data(self, record: GlucoseRecord):
        self.save_glucose_data_batch([record])
        return self.round_glucose_data(record)

    def save_glucose_data_batch(self, records: list[GlucoseRecord]) -> None:
        if not records:
            return
        rounded_records = [self.round_glucose_data(record) for record in records]
        saved_records = self.repository.save_batch(rounded_records)
        for saved in saved_records:
            self.event_publisher.publish(saved)

    def round_glucose_data(self, record: GlucoseRecord) -> GlucoseRecord:
        total_seconds = (
            record.measured_at.minute * 60
            + record.measured_at.second
            + record.measured_at.microsecond / 1000000
        )
        rounded_seconds = (
            round(total_seconds / QUARTER_HOUR_SECONDS) * QUARTER_HOUR_SECONDS
        )
        base_time = record.measured_at.replace(minute=0, second=0, microsecond=0)

        if rounded_seconds >= SECONDS_PER_HOUR:
            measured_at_rounded = base_time + datetime.timedelta(hours=1)
        else:
            measured_at_rounded = base_time + datetime.timedelta(
                seconds=int(rounded_seconds)
            )
        return GlucoseRecord(
            patient_id=record.patient_id,
            study_id=record.study_id,
            glucose_value=record.glucose_value,
            unit=record.unit,
            measured_at=record.measured_at,
            measured_at_rounded=measured_at_rounded,
        )
