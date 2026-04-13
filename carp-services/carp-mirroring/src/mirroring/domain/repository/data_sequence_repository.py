from abc import ABC, abstractmethod
from mirroring.domain.model import DataSequence

class IDataSequenceRepository(ABC):
    @abstractmethod
    def fetch(self, last_sequence_id: int) -> list[DataSequence]:
        pass  # pragma: no cover