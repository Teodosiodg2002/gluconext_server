from abc import ABC, abstractmethod

from domain.model.analytic_record import AnalyticRecord


class IAnalyticEventPublisherService(ABC):
    @abstractmethod
    def publish(self, analytic_record: AnalyticRecord) -> None:
        pass  # pragma: no cover
