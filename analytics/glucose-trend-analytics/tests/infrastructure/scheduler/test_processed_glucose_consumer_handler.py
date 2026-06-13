import json
from unittest.mock import Mock

import pytest

from application.dto.processed_glucose_message_dto import ProcessedGlucoseMessageDto
from application.usecase.process_incoming_processed_glucose_message_usecase import (
    ProcessIncomingProcessedGlucoseMessageUseCase,
)
from domain.exceptions import AnalyticsStoreUnavailable
from infrastructure.scheduler.processed_glucose_consumer_handler import (
    ProcessedGlucoseConsumerHandler,
)


def _valid_body() -> bytes:
    return json.dumps({"patient_id": "patient-1", "study_id": "study-1"}).encode()


@pytest.fixture
def delivery_mocks():
    channel = Mock()
    method = Mock()
    method.delivery_tag = 42
    return channel, method


def test_handle_message_valid_json_acks_and_executes_use_case(delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    mock_use_case = Mock(spec=ProcessIncomingProcessedGlucoseMessageUseCase)
    handler = ProcessedGlucoseConsumerHandler(mock_use_case)

    # Act
    handler.handle_message(channel, method, None, _valid_body())

    # Assert
    mock_use_case.execute.assert_called_once()
    assert isinstance(mock_use_case.execute.call_args[0][0], ProcessedGlucoseMessageDto)
    channel.basic_ack.assert_called_once_with(delivery_tag=42)


def test_handle_message_invalid_json_nacks_without_requeue(delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    mock_use_case = Mock(spec=ProcessIncomingProcessedGlucoseMessageUseCase)
    handler = ProcessedGlucoseConsumerHandler(mock_use_case)

    # Act
    handler.handle_message(channel, method, None, b"not-json")

    # Assert
    mock_use_case.execute.assert_not_called()
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=False)


def test_handle_message_store_unavailable_nacks_without_requeue(delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    mock_use_case = Mock(spec=ProcessIncomingProcessedGlucoseMessageUseCase)
    mock_use_case.execute.side_effect = AnalyticsStoreUnavailable("db down")
    handler = ProcessedGlucoseConsumerHandler(mock_use_case)

    # Act
    handler.handle_message(channel, method, None, _valid_body())

    # Assert
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=False)


def test_handle_message_unexpected_error_nacks_without_requeue(delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    mock_use_case = Mock(spec=ProcessIncomingProcessedGlucoseMessageUseCase)
    mock_use_case.execute.side_effect = RuntimeError("boom")
    handler = ProcessedGlucoseConsumerHandler(mock_use_case)

    # Act
    handler.handle_message(channel, method, None, _valid_body())

    # Assert
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=False)
