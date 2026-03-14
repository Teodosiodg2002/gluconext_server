from abc import ABC, abstractmethod
from domain.model.glucose_record import GlucoseRecord

class IProcessedGlucoseRepository(ABC):
    @abstractmethod
    def publish(self, record: GlucoseRecord) -> None:
        pass  # pragma: no cover