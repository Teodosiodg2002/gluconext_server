from abc import ABC, abstractmethod

from domain.model.analytic_record import AnalyticRecord

class IAnalyticsRepository(ABC):
    @abstractmethod
    def save(self, record: AnalyticRecord) -> AnalyticRecord | None:
        pass  # pragma: no cover