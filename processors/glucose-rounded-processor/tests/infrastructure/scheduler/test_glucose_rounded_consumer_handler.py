import json
from datetime import datetime, timezone
from unittest.mock import Mock

import pytest

from application.dto.glucose_message_dto import GlucoseMessageDto
from application.usecase.process_incoming_glucose_message_usecase import (
    ProcessIncomingGlucoseMessageUseCase,
)
from domain.exceptions import GlucoseRoundedStoreUnavailable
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


def test_handle_message_valid_json_acks_and_executes_use_case(delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    mock_use_case = Mock(spec=ProcessIncomingGlucoseMessageUseCase)
    handler = GlucoseRoundedConsumerHandler(mock_use_case)

    # Act
    handler.handle_message(channel, method, None, _valid_body())

    # Assert
    mock_use_case.execute.assert_called_once()
    assert isinstance(mock_use_case.execute.call_args[0][0], GlucoseMessageDto)
    channel.basic_ack.assert_called_once_with(delivery_tag=42)
    channel.basic_nack.assert_not_called()


def test_handle_message_invalid_json_nacks_without_requeue(delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    mock_use_case = Mock(spec=ProcessIncomingGlucoseMessageUseCase)
    handler = GlucoseRoundedConsumerHandler(mock_use_case)

    # Act
    handler.handle_message(channel, method, None, b"not-json")

    # Assert
    mock_use_case.execute.assert_not_called()
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=False)


def test_handle_message_store_unavailable_nacks_without_requeue(delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    mock_use_case = Mock(spec=ProcessIncomingGlucoseMessageUseCase)
    mock_use_case.execute.side_effect = GlucoseRoundedStoreUnavailable("db down")
    handler = GlucoseRoundedConsumerHandler(mock_use_case)

    # Act
    handler.handle_message(channel, method, None, _valid_body())

    # Assert
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=False)


def test_handle_message_unexpected_error_nacks_without_requeue(delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    mock_use_case = Mock(spec=ProcessIncomingGlucoseMessageUseCase)
    mock_use_case.execute.side_effect = RuntimeError("boom")
    handler = GlucoseRoundedConsumerHandler(mock_use_case)

    # Act
    handler.handle_message(channel, method, None, _valid_body())

    # Assert
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=False)
