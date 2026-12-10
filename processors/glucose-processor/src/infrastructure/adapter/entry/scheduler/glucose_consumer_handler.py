import logging
from typing import Any

from pydantic import ValidationError

from gluconext_common.schemas import validate
from application.dto.glucose_message_dto import GlucoseMessageDto
from application.mapper.glucose_message_dto_mapper import GlucoseMessageDtoMapper
from application.mapper.omh_glucose_mapper import GLUCOSE_DATA_TYPE, OmhGlucoseMapper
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

        # TFM (US #2, tarea #4): solo entra en el lote si cumple omh:blood-glucose y las reglas de dominio;
        # si no, se descarta sin guardarlo y sin reencolar.
        rejection_reason = self._rejection_reason(message)
        if rejection_reason:
            logger.error(
                "Glucose message rejected (event %s): %s",
                message.event_id,
                rejection_reason,
            )
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            return

        self._collector.offer(ch, message, method.delivery_tag)

    @staticmethod
    def _rejection_reason(message: GlucoseMessageDto) -> str | None:
        # TFM (US #2, tarea #4): primero omh:blood-glucose; después las reglas de dominio de GlucoseRecord
        # (p. ej., valor > 0), que OmH no fija. Si fallaran ya dentro del lote, _flush_batch reencolaría
        # el lote entero sin fin.
        try:
            omh_errors = validate(GLUCOSE_DATA_TYPE, OmhGlucoseMapper().to_omh_body(message))
            if omh_errors:
                return f"{GLUCOSE_DATA_TYPE}: " + "; ".join(omh_errors)
            GlucoseMessageDtoMapper().to_model(message)
        except ValueError as exception:  # unidad no admitida (UnsupportedGlucoseUnit) o regla de dominio
            return str(exception)
        return None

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
