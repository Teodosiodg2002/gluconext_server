from abc import ABC, abstractmethod
from typing import List

from domain.model.criteria import Criteria
from domain.model.step_record import StepRecord


class IStepRepository(ABC):
    @abstractmethod
    def fetch(self, criteria: Criteria) -> List[StepRecord]:
        pass  # pragma: no cover

    @abstractmethod
    def save(self, record: StepRecord) -> StepRecord | None:
        pass  # pragma: no cover

    @abstractmethod
    def save_batch(self, records: list[StepRecord]) -> list[StepRecord]:
        pass  # pragma: no cover
