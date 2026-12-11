import json
from datetime import datetime, timezone
from unittest.mock import Mock

import pytest

from application.dto.glucose_message_dto import GlucoseMessageDto
from application.usecase.process_incoming_glucose_message_usecase import (
    ProcessIncomingGlucoseMessageUseCase,
)
from domain.exceptions import GlucoseStoreUnavailable
from infrastructure.adapter.entry.scheduler.batch_consumer_config import (
    BatchConsumerConfig,
)
from infrastructure.adapter.entry.scheduler.glucose_consumer_handler import (
    GlucoseConsumerHandler,
)


def _valid_body() -> bytes:
    payload = {
        "data_type": "glucose",
        "patient_id": "123",
        "study_id": "456",
        "measured_at": int(
            datetime(2026, 3, 14, 10, 0, 0, tzinfo=timezone.utc).timestamp() * 1_000_000
        ),
        "source_id": 1,
        "event_id": "evt-1",
        "payload": {"value": 120.5, "unit": "mg/dL"},
    }
    return json.dumps(payload).encode()


@pytest.fixture
def delivery_mocks():
    channel = Mock()
    method = Mock()
    method.delivery_tag = 42
    return channel, method


@pytest.fixture
def batch_handler():
    mock_use_case = Mock(spec=ProcessIncomingGlucoseMessageUseCase)
    handler = GlucoseConsumerHandler(
        mock_use_case,
        batch_config=BatchConsumerConfig(batch_size=1, flush_interval_seconds=60),
    )
    return handler, mock_use_case


def test_handle_message_valid_json_acks_and_executes_use_case(batch_handler, delivery_mocks):
    channel, method = delivery_mocks
    handler, mock_use_case = batch_handler

    handler.handle_message(channel, method, None, _valid_body())

    mock_use_case.execute_batch.assert_called_once()
    messages = mock_use_case.execute_batch.call_args[0][0]
    assert len(messages) == 1
    assert isinstance(messages[0], GlucoseMessageDto)
    assert messages[0].patient_id == "123"
    channel.basic_ack.assert_called_once_with(delivery_tag=42, multiple=True)
    channel.basic_nack.assert_not_called()


def test_handle_message_invalid_json_nacks_without_requeue(delivery_mocks):
    channel, method = delivery_mocks
    mock_use_case = Mock(spec=ProcessIncomingGlucoseMessageUseCase)
    handler = GlucoseConsumerHandler(
        mock_use_case,
        batch_config=BatchConsumerConfig(batch_size=1, flush_interval_seconds=60),
    )

    handler.handle_message(channel, method, None, b"not-json")

    mock_use_case.execute_batch.assert_not_called()
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=False)
    channel.basic_ack.assert_not_called()


def test_handle_message_store_unavailable_nacks_with_requeue(batch_handler, delivery_mocks):
    channel, method = delivery_mocks
    handler, mock_use_case = batch_handler
    mock_use_case.execute_batch.side_effect = GlucoseStoreUnavailable("db down")

    handler.handle_message(channel, method, None, _valid_body())

    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=True)
    channel.basic_ack.assert_not_called()


def test_handle_message_unexpected_error_nacks_with_requeue(batch_handler, delivery_mocks):
    channel, method = delivery_mocks
    handler, mock_use_case = batch_handler
    mock_use_case.execute_batch.side_effect = RuntimeError("boom")

    handler.handle_message(channel, method, None, _valid_body())

    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=True)


# TFM (US #2, tarea #5): validación omh:blood-glucose y reglas de dominio antes del lote.
def _body_with(payload: dict, measured_at: int | None = None) -> bytes:
    message = json.loads(_valid_body())
    message["payload"] = payload
    if measured_at is not None:
        message["measured_at"] = measured_at
    return json.dumps(message).encode()


def test_handle_message_mobile_unit_enters_batch(batch_handler, delivery_mocks):
    channel, method = delivery_mocks
    handler, mock_use_case = batch_handler

    handler.handle_message(channel, method, None, _body_with({"value": 120, "unit": "mgdl"}))

    mock_use_case.execute_batch.assert_called_once()
    channel.basic_ack.assert_called_once_with(delivery_tag=42, multiple=True)
    channel.basic_nack.assert_not_called()


@pytest.mark.parametrize(
    "payload",
    [
        {"unit": "mg/dL"},  # falta el valor (OmH)
        {"value": "120", "unit": "mg/dL"},  # el valor no es un número (OmH)
        {"value": 120},  # falta la unidad
        {"value": 120, "unit": "mg/dl"},  # unidad no admitida
        {"value": 0, "unit": "mg/dL"},  # dominio: valor > 0
        {"value": -5, "unit": "mgdl"},  # dominio: valor > 0
    ],
)
def test_handle_message_invalid_reading_nacks_without_requeue_and_skips_batch(
    batch_handler, delivery_mocks, payload, caplog
):
    channel, method = delivery_mocks
    handler, mock_use_case = batch_handler

    handler.handle_message(channel, method, None, _body_with(payload))

    mock_use_case.execute_batch.assert_not_called()
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=False)
    channel.basic_ack.assert_not_called()
    assert "Glucose message rejected (event evt-1)" in caplog.text


def test_handle_message_out_of_range_date_nacks_without_requeue(batch_handler, delivery_mocks):
    channel, method = delivery_mocks
    handler, mock_use_case = batch_handler

    handler.handle_message(
        channel, method, None, _body_with({"value": 120, "unit": "mg/dL"}, measured_at=10**20)
    )

    mock_use_case.execute_batch.assert_not_called()
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=False)


def test_handle_message_invalid_reading_in_a_mixed_batch_only_drops_itself():
    # Lote de 2: entran las lecturas 1 y 3; la 2 (valor negativo) se descarta sin arrastrar a las demás.
    channel = Mock()
    mock_use_case = Mock(spec=ProcessIncomingGlucoseMessageUseCase)
    handler = GlucoseConsumerHandler(
        mock_use_case,
        batch_config=BatchConsumerConfig(batch_size=2, flush_interval_seconds=60),
    )

    for delivery_tag, value in [(1, 120), (2, -5), (3, 130)]:
        body = _body_with({"value": value, "unit": "mgdl"})
        handler.handle_message(channel, Mock(delivery_tag=delivery_tag), None, body)

    mock_use_case.execute_batch.assert_called_once()
    saved = mock_use_case.execute_batch.call_args[0][0]
    assert [message.payload["value"] for message in saved] == [120, 130]
    channel.basic_nack.assert_called_once_with(delivery_tag=2, requeue=False)
    channel.basic_ack.assert_called_once_with(delivery_tag=3, multiple=True)
