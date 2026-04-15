from abc import ABC, abstractmethod
from domain.model.step_record import StepRecord

class IProcessedStepEventPublisherService(ABC):
    @abstractmethod
    def publish(self, step_record: StepRecord) -> None:
        pass  # pragma: no cover