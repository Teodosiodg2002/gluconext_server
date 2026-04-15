from abc import ABC, abstractmethod

from domain.model.analytic_record import AnalyticRecord

class IAnalyticPublisher(ABC):
    @abstractmethod
    def publish(self, record: AnalyticRecord) -> None:
        pass  # pragma: no cover
