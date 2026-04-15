from abc import ABC, abstractmethod

from domain.model.glucose_record import GlucoseRecord


class IProcessedGlucoseEventPublisherService(ABC):
    @abstractmethod
    def publish(self, glucose_record: GlucoseRecord) -> None:
        pass  # pragma: no cover
