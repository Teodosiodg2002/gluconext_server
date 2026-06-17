import json
from datetime import datetime, timezone
from unittest.mock import Mock

import pytest

from application.dto.glucose_message_dto import GlucoseMessageDto
from application.usecase.process_incoming_glucose_message_usecase import (
    ProcessIncomingGlucoseMessageUseCase,
)
from domain.exceptions import GlucoseRoundedStoreUnavailable
from infrastructure.scheduler.batch_consumer_config import BatchConsumerConfig
from infrastructure.scheduler.glucose_rounded_consumer_handler import (
    GlucoseRoundedConsumerHandler,
)


def _valid_body() -> bytes:
    payload = {
        "patient_id": "123",
        "study_id": "456",
        "measured_at": int(
            datetime(2026, 3, 14, 10, 0, 0, tzinfo=timezone.utc).timestamp() * 1_000_000
        ),
        "source_id": 1,
        "event_id": "evt-1",
        "payload": {"value": 118.0, "unit": "mg/dL"},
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
    handler = GlucoseRoundedConsumerHandler(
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
    handler = GlucoseRoundedConsumerHandler(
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
    mock_use_case.execute_batch.side_effect = GlucoseRoundedStoreUnavailable("db down")

    handler.handle_message(channel, method, None, _valid_body())

    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=True)
    channel.basic_ack.assert_not_called()


def test_handle_message_unexpected_error_nacks_with_requeue(batch_handler, delivery_mocks):
    channel, method = delivery_mocks
    handler, mock_use_case = batch_handler
    mock_use_case.execute_batch.side_effect = RuntimeError("boom")

    handler.handle_message(channel, method, None, _valid_body())

    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=True)
    channel.basic_ack.assert_not_called()
