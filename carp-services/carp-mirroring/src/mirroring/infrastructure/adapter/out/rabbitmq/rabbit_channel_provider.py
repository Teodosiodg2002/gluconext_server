import logging
from typing import Any

import pika

from mirroring.domain.exceptions import MessagingUnavailable
from mirroring.infrastructure.adapter.out.config import RabbitMQConfig
from mirroring.infrastructure.adapter.out.rabbitmq.rabbit_connection import connect as rabbit_connect

logger = logging.getLogger(__name__)


class RabbitChannelProvider:
    """Mantiene conexión/canal Pika y devuelve un canal listo para publicar."""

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
                "RabbitMQ: no hay canal disponible tras reconectar"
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
