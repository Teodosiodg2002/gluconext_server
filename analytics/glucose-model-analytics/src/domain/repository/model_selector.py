# TFM (US #7, tarea #11): lo que la Analytics le pide al selector.
from abc import ABC, abstractmethod

from application.service.glucose_model import GlucoseModel


class IModelSelector(ABC):
    @abstractmethod
    def find_model(self, patient_id: str) -> tuple[str, GlucoseModel] | None:
        """El nombre del modelo que le toca y el modelo, ya abierto. None si no hay ninguno que sirva."""
        pass  # pragma: no cover
