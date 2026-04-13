import hashlib
import json
import logging
import pika
import pika.exceptions
from typing import Any

from mirroring.domain.exceptions import MessagingUnavailable
from mirroring.domain.model.measurement_event import MeasurementEvent
from mirroring.infrastructure.out.config import RabbitMQSettings
from mirroring.infrastructure.out.rabbit_channel_provider import RabbitChannelProvider

logger = logging.getLogger(__name__)

class RabbitMeasurementEventPublisher:
    """Publica en RabbitMQ los eventos de medición (lista de MeasurementEvent de aplicación)."""

    def __init__(
        self, channel_provider: RabbitChannelProvider, settings: RabbitMQSettings
    ) -> None:
        self._channel_provider = channel_provider
        self._settings = settings

    def publish(self, events: list[MeasurementEvent]) -> None:
        try:
            channel = self._channel_provider.get_channel()
            for ev in events:
                body = self._measurement_event_to_payload(ev)
                channel.basic_publish(
                    exchange=self._settings.exchange_name,
                    routing_key=self._routing_key(body),
                    body=json.dumps(body),
                    properties=pika.BasicProperties(delivery_mode=2),
                )
        except pika.exceptions.AMQPError as exc:
            raise MessagingUnavailable(
                "Error AMQP al publicar eventos de medición"
            ) from exc

    def _measurement_event_to_payload(self, ev: MeasurementEvent) -> dict[str, Any]:
        m = ev.measurement
        dt = m.data_type.lower()

        event_id = hashlib.sha256(
            f"{ev.source_id}|{m.measured_at}|{m.data_type}".encode()
        ).hexdigest()

        return {
            "event_type": "MEASUREMENT_RECORDED",
            "data_type": dt,
            "patient_id": m.patient_id,
            "study_id": m.study_id,
            "measured_at": m.measured_at,
            "source_id": ev.source_id,
            "event_id": event_id,
            "payload": m.data,
        }


    def _routing_key(self, event_payload: dict[str, Any]) -> str:
        code = event_payload.get("data_type")
        if isinstance(code, str) and code.strip():
            return code.strip()
        logger.warning("missing or empty data_type, using routing key 'unknown'")
        return "unknown"