import json
from datetime import datetime, timezone
from unittest.mock import Mock

import pytest

from application.dto.step_message_dto import StepMessageDto
from application.usecase.process_incoming_step_message_usecase import (
    ProcessIncomingStepMessageUseCase,
)
from domain.exceptions import StepStoreUnavailable
from infrastructure.scheduler.step_consumer_handler import StepConsumerHandler


def _valid_body() -> bytes:
    payload = {
        "patient_id": "123",
        "study_id": "456",
        "measured_at": int(
            datetime(2026, 3, 14, 10, 0, 0, tzinfo=timezone.utc).timestamp() * 1000
        ),
        "source_id": 1,
        "event_id": "evt-1",
        "payload": {"steps": 5000, "unit": "count"},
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
    mock_use_case = Mock(spec=ProcessIncomingStepMessageUseCase)
    handler = StepConsumerHandler(mock_use_case)

    # Act
    handler.handle_message(channel, method, None, _valid_body())

    # Assert
    mock_use_case.execute.assert_called_once()
    assert isinstance(mock_use_case.execute.call_args[0][0], StepMessageDto)
    channel.basic_ack.assert_called_once_with(delivery_tag=42)


def test_handle_message_invalid_json_nacks_without_requeue(delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    mock_use_case = Mock(spec=ProcessIncomingStepMessageUseCase)
    handler = StepConsumerHandler(mock_use_case)

    # Act
    handler.handle_message(channel, method, None, b"not-json")

    # Assert
    mock_use_case.execute.assert_not_called()
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=False)


def test_handle_message_store_unavailable_nacks_without_requeue(delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    mock_use_case = Mock(spec=ProcessIncomingStepMessageUseCase)
    mock_use_case.execute.side_effect = StepStoreUnavailable("db down")
    handler = StepConsumerHandler(mock_use_case)

    # Act
    handler.handle_message(channel, method, None, _valid_body())

    # Assert
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=False)


def test_handle_message_unexpected_error_nacks_without_requeue(delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    mock_use_case = Mock(spec=ProcessIncomingStepMessageUseCase)
    mock_use_case.execute.side_effect = RuntimeError("boom")
    handler = StepConsumerHandler(mock_use_case)

    # Act
    handler.handle_message(channel, method, None, _valid_body())

    # Assert
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=False)
