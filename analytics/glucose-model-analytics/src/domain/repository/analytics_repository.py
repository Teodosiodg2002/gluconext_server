# TFM (US #7, tarea #11): como en glucose-weight-linear-analytics, sin guardar de una en una, que aquí no se usa.
from abc import ABC, abstractmethod

from domain.model.analytic_record import AnalyticRecord
from domain.model.criteria import Criteria


class IAnalyticsRepository(ABC):
    @abstractmethod
    def fetch(self, criteria: Criteria) -> list[AnalyticRecord]:
        pass  # pragma: no cover

    @abstractmethod
    def save_batch(self, records: list[AnalyticRecord]) -> list[AnalyticRecord]:
        pass  # pragma: no cover
