import json
import logging

import pika

from application.service.processed_step_event_publisher_service import (
    IProcessedStepEventPublisherService,
)
from domain.exceptions.messaging_unavailable import MessagingUnavailable
from domain.model.step_record import StepRecord
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit.rabbit_channel_provider import RabbitChannelProvider

logger = logging.getLogger(__name__)


class RabbitProcessedStepEventPublisherService(IProcessedStepEventPublisherService):
    """Publishes step events to RabbitMQ."""

    def __init__(
        self,
        channel_provider: RabbitChannelProvider,
        config: RabbitMQConfig,
    ) -> None:
        self._channel_provider = channel_provider
        self._config = config

    def publish(self, step_record: StepRecord) -> None:
        body = json.dumps(step_record.to_dict())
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
                "Error AMQP when publishing processed step event"
            ) from exc
        logger.debug(
            "Step event published: %s",
            body,
        )
