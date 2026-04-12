from abc import ABC, abstractmethod

from mirroring.domain.model.data_sequence import DataSequence


class IMirroringRepository(ABC):
    @abstractmethod
    def get_last_data_sequence(self) -> DataSequence | None:
        """Última fila reflejada, o None si aún no hay checkpoint."""
        ...  # pragma: no cover

    @abstractmethod
    def save_data_sequences(self, data_sequences: list[DataSequence]) -> None:
        ...  # pragma: no cover