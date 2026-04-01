import json
import logging
import time
from contextlib import contextmanager

import pika

from domain.model.glucose_record import GlucoseRecord
from domain.repository.processed_glucose_repository import IProcessedGlucoseRepository
from infrastructure.adapter.config.rabbitmq_config import RabbitMQSettings

logger = logging.getLogger(__name__)

_RETRY_SLEEP_SEC = 5
_LOG_WAIT_INTERVAL_SEC = 20.0

@contextmanager
def _suppress_pika_logging():
    root = logging.getLogger("pika")
    prev = root.level
    root.setLevel(logging.CRITICAL)
    try:
        yield
    finally:
        root.setLevel(prev)


class ProcessedGlucoseRabbitMQRepository(IProcessedGlucoseRepository):
    def __init__(self):
        self.settings = RabbitMQSettings()
        self._credentials = pika.PlainCredentials(
            self.settings.rabbit_user,
            self.settings.rabbit_password,
        )
        self.connection: pika.BlockingConnection | None = None
        self.channel = None
        self._connect_until_ready()

    def _connect_until_ready(self) -> None:
        next_log_at = 0.0
        while True:
            try:
                with _suppress_pika_logging():
                    self.connection = pika.BlockingConnection(
                        pika.ConnectionParameters(
                            host=self.settings.rabbit_host,
                            credentials=self._credentials,
                            heartbeat=600,
                            connection_attempts=1,
                            retry_delay=1,
                            socket_timeout=10,
                        )
                    )
                    self.channel = self.connection.channel()
                    self.channel.exchange_declare(
                        exchange=self.settings.exchange_name,
                        exchange_type="topic",
                        durable=True,
                    )
                logger.info(
                    "Publisher glucosa procesada: RabbitMQ listo (host=%s, exchange=%s)",
                    self.settings.rabbit_host,
                    self.settings.exchange_name,
                )
                return
            except (
                pika.exceptions.AMQPConnectionError,
                ConnectionResetError,
                OSError,
            ) as e:
                now = time.monotonic()
                if now >= next_log_at:
                    logger.warning(
                        "Publisher: RabbitMQ no disponible (%s). Reintento en %ss…",
                        e,
                        _RETRY_SLEEP_SEC,
                    )
                    next_log_at = now + _LOG_WAIT_INTERVAL_SEC
                time.sleep(_RETRY_SLEEP_SEC)

    def publish(self, record: GlucoseRecord) -> None:
        body = json.dumps(record.to_dict())
        try:
            self.channel.basic_publish(
                exchange=self.settings.exchange_name,
                routing_key=self.settings.routing_key_outgoing,
                body=body,
                properties=pika.BasicProperties(delivery_mode=2),
            )
        except (pika.exceptions.AMQPConnectionError, ConnectionResetError, OSError):
            self.connection = None
            self.channel = None
            self._connect_until_ready()
            self.channel.basic_publish(
                exchange=self.settings.exchange_name,
                routing_key=self.settings.routing_key_outgoing,
                body=body,
                properties=pika.BasicProperties(delivery_mode=2),
            )
        logger.debug(
            "Evento de glucosa procesada publicado: %s",
            body,
        )
