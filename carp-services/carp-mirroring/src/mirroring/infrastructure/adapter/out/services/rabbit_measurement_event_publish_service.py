import hashlib
import json
import logging
import pika
import pika.exceptions
from typing import Any

from mirroring.application.services.measurement_event_publisher_service import MeasurementEventPublisherService
from mirroring.domain.exceptions import MessagingUnavailable
from mirroring.domain.model.measurement import Measurement
from mirroring.infrastructure.adapter.out.config import RabbitMQConfig
from mirroring.infrastructure.adapter.out.rabbitmq.rabbit_channel_provider import RabbitChannelProvider

logger = logging.getLogger(__name__)

class RabbitMeasurementEventPublishService (MeasurementEventPublisherService):
    """Publica en RabbitMQ los eventos de medición (lista de MeasurementEvent de aplicación)."""

    def __init__(
        self, channel_provider: RabbitChannelProvider, config: RabbitMQConfig
    ) -> None:
        self._channel_provider = channel_provider
        self._config = config

    def publish(self, events: list[Measurement]) -> None:
        try:
            channel = self._channel_provider.get_channel()
            for ev in events:
                body = self._measurement_event_to_payload(ev)
                channel.basic_publish(
                    exchange=self._config.exchange_name,
                    routing_key=self._routing_key(body),
                    body=json.dumps(body),
                    properties=pika.BasicProperties(delivery_mode=2),
                )
        except pika.exceptions.AMQPError as exc:
            raise MessagingUnavailable(
                "Error AMQP al publicar eventos de medición"
            ) from exc

    def _measurement_event_to_payload(self, m: Measurement) -> dict[str, Any]:
        dt = m.data_type.lower()

        event_id = hashlib.sha256(
            f"{m.source_id}|{m.measured_at}|{m.data_type}".encode()
        ).hexdigest()

        return {
            "event_type": "MEASUREMENT_RECORDED",
            "data_type": dt,
            "patient_id": m.patient_id,
            "study_id": m.study_id,
            "measured_at": m.measured_at,
            "source_id": m.source_id,
            "event_id": event_id,
            "payload": m.data,
        }


    def _routing_key(self, event_payload: dict[str, Any]) -> str:
        code = event_payload.get("data_type")
        if isinstance(code, str) and code.strip():
            return code.strip()
        logger.warning("missing or empty data_type, using routing key 'unknown'")
        return "unknown"