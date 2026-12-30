# TFM (US #7, tarea #11): como en glucose-weight-linear-analytics. El mensaje no lleva el nombre del modelo,
# porque de él se puede deducir el sexo del paciente: se queda en la base de datos de esta Analytics.
import json
import logging

import pika

from application.service.analytic_event_publisher_service import (
    IAnalyticEventPublisherService,
)
from domain.exceptions.messaging_unavailable import MessagingUnavailable
from domain.model.analytic_record import AnalyticRecord
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit.rabbit_channel_provider import RabbitChannelProvider

logger = logging.getLogger(__name__)


class RabbitAnalyticEventPublisherService(IAnalyticEventPublisherService):
    """Publica en RabbitMQ los eventos de analytics ya persistidos."""

    def __init__(
        self,
        channel_provider: RabbitChannelProvider,
        config: RabbitMQConfig,
    ) -> None:
        self._channel_provider = channel_provider
        self._config = config

    def publish(self, analytic_record: AnalyticRecord) -> None:
        body = json.dumps(
            {
                "analytic_id": (
                    str(analytic_record.id) if analytic_record.id is not None else None
                ),
                "study_id": str(analytic_record.study_id),
                "patient_id": str(analytic_record.patient_id),
                "predicted_value": analytic_record.predicted_value,
                "predicted_at": (
                    analytic_record.predicted_at.isoformat()
                    if analytic_record.predicted_at
                    else None
                ),
            }
        )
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
                "Error AMQP al publicar evento de analytics glucose-model"
            ) from exc
        logger.debug("Evento de analytics glucose-model publicado")
