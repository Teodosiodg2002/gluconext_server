# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
import logging
from typing import Any

import pika

from domain.exceptions.messaging_unavailable import MessagingUnavailable
from infrastructure.adapter.out.config.rabbitmq_config import RabbitMQConfig
from infrastructure.adapter.out.rabbit.rabbit_connection import (
    connect_analytic_publisher as rabbit_connect,
)

logger = logging.getLogger(__name__)


class RabbitChannelProvider:
    """Keep a Pika connection/channel and return a ready-to-publish channel."""

    def __init__(self, config: RabbitMQConfig) -> None:
        self._config = config
        self._connection: pika.BlockingConnection | None = None
        self._channel: Any = None

    def get_channel(self) -> pika.channel.Channel:
        if self._needs_reconnect():
            self._close_connection_quietly()
            self._connection, self._channel = rabbit_connect(self._config)
        if self._channel is None:
            raise MessagingUnavailable(
                "RabbitMQ: no channel available after reconnect"
            )
        return self._channel

    def _needs_reconnect(self) -> bool:
        if not self._connection or not self._connection.is_open:
            return True
        if not self._channel or not self._channel.is_open:
            return True
        return False

    def _close_connection_quietly(self) -> None:
        if self._connection and self._connection.is_open:
            try:
                self._connection.close()
            except Exception:
                pass
        self._connection = None
        self._channel = None

    def close(self) -> None:
        self._close_connection_quietly()
        logger.info("rabbitmq provider closed")
