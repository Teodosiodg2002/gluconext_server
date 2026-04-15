import json
import logging

import pika

from application.service.processed_glucose_event_publisher_service import (
    IProcessedGlucoseEventPublisherService,
)
from domain.exceptions.messaging_unavailable import MessagingUnavailable
from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit.rabbit_channel_provider import RabbitChannelProvider

logger = logging.getLogger(__name__)


class RabbitProcessedGlucoseEventPublisherService(
    IProcessedGlucoseEventPublisherService
):
    """Publica en RabbitMQ los eventos de glucosa ya persistida."""

    def __init__(
        self,
        channel_provider: RabbitChannelProvider,
        config: RabbitMQConfig,
    ) -> None:
        self._channel_provider = channel_provider
        self._config = config

    def publish(self, glucose_record: GlucoseRecord) -> None:
        body = json.dumps(glucose_record.to_dict())
        try:
            channel = self._channel_provider.get_channel()
            channel.basic_publish(
                exchange=self._config.exchange_name,
                routing_key=self._config.routing_key_outgoing,
                body=body,
                properties=pika.BasicProperties(delivery_mode=2),
            )
        except pika.exceptions.AMQPError as exc:
            raise MessagingUnavailable(
                "Error AMQP al publicar evento de glucosa procesada"
            ) from exc
        logger.debug(
            "Evento de glucosa procesada publicado: %s",
            body,
        )
