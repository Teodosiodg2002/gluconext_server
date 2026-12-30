# TFM (US #7, tarea #11): como en glucose-weight-linear-analytics, con dos cambios: no escribe de qué paciente es
# cada aviso, y solo vuelve a intentarlo si falla la base de datos.
import logging
from typing import Any

from pydantic import ValidationError

from application.dto.processed_glucose_message_dto import ProcessedGlucoseMessageDto
from application.usecase.process_incoming_processed_glucose_message_usecase import (
    ProcessIncomingProcessedGlucoseMessageUseCase,
)
from domain.exceptions import AnalyticsStoreUnavailable
from infrastructure.scheduler.batch_consumer_config import BatchConsumerConfig
from infrastructure.scheduler.message_batch_collector import (
    BufferedDelivery,
    MessageBatchCollector,
)

logger = logging.getLogger(__name__)


class ProcessedGlucoseConsumerHandler:
    """Procesa mensajes RabbitMQ en lotes: validación, caso de uso y ack/nack."""

    def __init__(
        self,
        use_case: ProcessIncomingProcessedGlucoseMessageUseCase,
        batch_config: BatchConsumerConfig | None = None,
    ) -> None:
        self._use_case = use_case
        config = batch_config or BatchConsumerConfig()
        self._collector = MessageBatchCollector[ProcessedGlucoseMessageDto](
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
            message = ProcessedGlucoseMessageDto.model_validate_json(body)
        except ValidationError as exception:
            logger.error("Processed glucose message invalid: %s", exception)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            return

        self._collector.offer(ch, message, method.delivery_tag)

    def _flush_batch(
        self,
        ch: Any,
        batch: list[BufferedDelivery[ProcessedGlucoseMessageDto]],
    ) -> None:
        if not batch:
            return

        try:
            self._use_case.execute_batch([item.message for item in batch])
            ch.basic_ack(delivery_tag=batch[-1].delivery_tag, multiple=True)
            logger.info(
                "Processed and acked batch of %s glucose-model analytics messages",
                len(batch),
            )
        except AnalyticsStoreUnavailable as exception:
            logger.error("SQLAlchemy batch (analytics glucose-model): %s", exception)
            for item in batch:
                ch.basic_nack(delivery_tag=item.delivery_tag, requeue=True)
        except Exception:
            # Repetirlo daría el mismo error una y otra vez. Con la próxima lectura se predice de nuevo.
            logger.exception("unexpected error processing analytics glucose-model batch; not retried")
            for item in batch:
                ch.basic_nack(delivery_tag=item.delivery_tag, requeue=False)
