from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Generic, TypeVar

logger = logging.getLogger(__name__)

TMessage = TypeVar("TMessage")


@dataclass(frozen=True, slots=True)
class BufferedDelivery(Generic[TMessage]):
    message: TMessage
    delivery_tag: int


class MessageBatchCollector(Generic[TMessage]):
    """Acumula entregas RabbitMQ y dispara flush por tamaño o tiempo."""

    def __init__(
        self,
        *,
        batch_size: int,
        flush_interval_seconds: float,
        on_flush: Callable[[Any, list[BufferedDelivery[TMessage]]], None],
    ) -> None:
        self._batch_size = batch_size
        self._flush_interval_seconds = flush_interval_seconds
        self._on_flush = on_flush
        self._buffer: list[BufferedDelivery[TMessage]] = []
        self._lock = threading.Lock()
        self._channel: Any = None
        self._timer: threading.Timer | None = None

    def offer(self, channel: Any, message: TMessage, delivery_tag: int) -> None:
        self._channel = channel
        should_flush = False
        with self._lock:
            self._buffer.append(
                BufferedDelivery(message=message, delivery_tag=delivery_tag)
            )
            if len(self._buffer) >= self._batch_size:
                should_flush = True
            elif self._timer is None:
                self._schedule_timer_locked()

        if should_flush:
            self._flush(channel)

    def _schedule_timer_locked(self) -> None:
        timer = threading.Timer(self._flush_interval_seconds, self._on_timer_elapsed)
        timer.daemon = True
        self._timer = timer
        timer.start()

    def _on_timer_elapsed(self) -> None:
        channel = self._channel
        if channel is None or getattr(channel, "is_closed", False):
            return
        connection = getattr(channel, "connection", None)
        if connection is None or getattr(connection, "is_closed", False):
            return
        connection.add_callback_threadsafe(lambda: self._flush(channel))

    def _flush(self, channel: Any) -> None:
        with self._lock:
            if not self._buffer:
                self._cancel_timer_locked()
                return
            batch = self._buffer
            self._buffer = []
            self._cancel_timer_locked()

        logger.debug("Flushing batch of %s messages", len(batch))
        self._on_flush(channel, batch)

    def _cancel_timer_locked(self) -> None:
        if self._timer is not None:
            self._timer.cancel()
            self._timer = None
