from abc import ABC, abstractmethod
from typing import List

from domain.model.glucose_record import GlucoseRecord
from domain.model.criteria import Criteria


class IGlucoseRepository(ABC):
    @abstractmethod
    def fetch(self, criteria: Criteria) -> List[GlucoseRecord]:
        pass  # pragma: no cover

    @abstractmethod
    def save(self, record: GlucoseRecord) -> GlucoseRecord | None:
        pass  # pragma: no cover

    @abstractmethod
    def save_batch(self, records: list[GlucoseRecord]) -> list[GlucoseRecord]:
        pass  # pragma: no cover
