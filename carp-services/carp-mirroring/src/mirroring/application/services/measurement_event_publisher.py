from __future__ import annotations

from typing import Protocol
from mirroring.domain.model.measurement_event import MeasurementEvent

class MeasurementEventPublisher(Protocol):
    """Puerto: publicar eventos de medición hacia la mensajería."""

    def publish(self, events: list[MeasurementEvent]) -> None:
        ...