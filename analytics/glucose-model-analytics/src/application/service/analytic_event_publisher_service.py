# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from abc import ABC, abstractmethod

from domain.model.analytic_record import AnalyticRecord


class IAnalyticEventPublisherService(ABC):
    @abstractmethod
    def publish(self, analytic_record: AnalyticRecord) -> None:
        pass  # pragma: no cover
