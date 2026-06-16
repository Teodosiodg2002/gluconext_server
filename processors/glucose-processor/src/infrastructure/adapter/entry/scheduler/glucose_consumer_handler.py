import logging
from typing import Any

from pydantic import ValidationError

from application.dto.glucose_message_dto import GlucoseMessageDto
from application.usecase.process_incoming_glucose_message_usecase import (
    ProcessIncomingGlucoseMessageUseCase,
)
from domain.exceptions import GlucoseStoreUnavailable
from infrastructure.adapter.entry.scheduler.batch_consumer_config import (
    BatchConsumerConfig,
)
from infrastructure.adapter.entry.scheduler.message_batch_collector import (
    BufferedDelivery,
    MessageBatchCollector,
)

logger = logging.getLogger(__name__)


class GlucoseConsumerHandler:
    """Procesa mensajes RabbitMQ en lotes: validación, persistencia y ack/nack."""

    def __init__(
        self,
        use_case: ProcessIncomingGlucoseMessageUseCase,
        batch_config: BatchConsumerConfig | None = None,
    ) -> None:
        self._use_case = use_case
        config = batch_config or BatchConsumerConfig()
        self._collector = MessageBatchCollector[GlucoseMessageDto](
            batch_size=config.batch_size,
            flush_interval_seconds=config.flush_interval_seconds,
            on_flush=self._flush_batch,
        )

    def handle_message(
        self,
        ch: Any,
        method: Any,
        properties: Any,
        body: bytes,
    ) -> None:
        try:
            message = GlucoseMessageDto.model_validate_json(body)
            logger.info(
                "Glucose event received at %s for patient %s and study %s",
                message.measured_at,
                message.patient_id,
                message.study_id,
            )
        except ValidationError as exception:
            logger.error("Glucose message invalid: %s", exception)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            return

        self._collector.offer(ch, message, method.delivery_tag)

    def _flush_batch(
        self,
        ch: Any,
        batch: list[BufferedDelivery[GlucoseMessageDto]],
    ) -> None:
        if not batch:
            return

        try:
            self._use_case.execute_batch([item.message for item in batch])
            ch.basic_ack(delivery_tag=batch[-1].delivery_tag, multiple=True)
            logger.info("Persisted and acked batch of %s glucose messages", len(batch))
        except GlucoseStoreUnavailable as exception:
            logger.error("SQLAlchemy batch (glucose): %s", exception)
            for item in batch:
                ch.basic_nack(delivery_tag=item.delivery_tag, requeue=True)
        except Exception:
            logger.exception(
                "unexpected error processing glucose batch; nack with requeue"
            )
            for item in batch:
                ch.basic_nack(delivery_tag=item.delivery_tag, requeue=True)
