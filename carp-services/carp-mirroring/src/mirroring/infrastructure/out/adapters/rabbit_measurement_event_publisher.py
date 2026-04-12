from __future__ import annotations

import hashlib
import json
import logging
import pika
from typing import Any

from mirroring.infrastructure.out.config import RabbitMQSettings
from mirroring.domain.model.measurement_event import MeasurementEvent

logger = logging.getLogger(__name__)

def _measurement_event_to_payload(ev: MeasurementEvent) -> dict[str, Any]:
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


def _routing_key(event_payload: dict[str, Any]) -> str:
    code = event_payload.get("data_type")
    if isinstance(code, str) and code.strip():
        return code.strip()
    logger.warning("missing or empty data_type, using routing key 'unknown'")
    return "unknown"


class RabbitMeasurementEventPublisher:
    """Publica en RabbitMQ los eventos de medición (lista de MeasurementEvent de aplicación)."""

    def __init__(self, channel: Any, settings: RabbitMQSettings) -> None:
        self._channel = channel
        self._settings = settings

    def publish(self, events: list[MeasurementEvent]) -> None:
        for ev in events:
            body = _measurement_event_to_payload(ev)
            self._channel.basic_publish(
                exchange=self._settings.exchange_name,
                routing_key=_routing_key(body),
                body=json.dumps(body),
                properties=pika.BasicProperties(delivery_mode=2),
            )
