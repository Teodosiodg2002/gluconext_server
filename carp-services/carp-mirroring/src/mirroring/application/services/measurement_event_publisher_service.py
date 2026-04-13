from mirroring.domain.model.measurement import Measurement

class MeasurementEventPublisherService():
    """Puerto: publicar eventos de medición hacia la mensajería."""

    def publish(self, events: list[Measurement]) -> None:
        ...