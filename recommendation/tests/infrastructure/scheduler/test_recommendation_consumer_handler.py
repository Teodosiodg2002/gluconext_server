import json
from unittest.mock import Mock

import pytest

from application.dto.recommendation_message_dto import RecommendationMessageDto
from application.usecase.process_incoming_recommendation_message_usecase import (
    ProcessIncomingRecommendationMessageUseCase,
)
from domain.exceptions import RecommendationStoreUnavailable
from infrastructure.scheduler.batch_consumer_config import BatchConsumerConfig
from infrastructure.scheduler.recommendation_consumer_handler import (
    RecommendationConsumerHandler,
)


def _valid_body() -> bytes:
    payload = {
        "study_id": "study-1",
        "patient_id": "patient-1",
        "predicted_value": 110.0,
        "analytic_id": "analytic-1",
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
    mock_use_case = Mock(spec=ProcessIncomingRecommendationMessageUseCase)
    handler = RecommendationConsumerHandler(
        mock_use_case,
        batch_config=BatchConsumerConfig(batch_size=1, flush_interval_seconds=60),
    )
    return handler, mock_use_case


def test_handle_message_valid_json_acks_and_executes_use_case(batch_handler, delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    handler, mock_use_case = batch_handler

    # Act
    handler.handle_message(channel, method, None, _valid_body())

    # Assert
    mock_use_case.execute_batch.assert_called_once()
    messages = mock_use_case.execute_batch.call_args[0][0]
    assert len(messages) == 1
    assert isinstance(messages[0], RecommendationMessageDto)
    channel.basic_ack.assert_called_once_with(delivery_tag=42, multiple=True)
    channel.basic_nack.assert_not_called()


def test_handle_message_invalid_json_nacks_without_requeue(delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    mock_use_case = Mock(spec=ProcessIncomingRecommendationMessageUseCase)
    handler = RecommendationConsumerHandler(
        mock_use_case,
        batch_config=BatchConsumerConfig(batch_size=1, flush_interval_seconds=60),
    )

    # Act
    handler.handle_message(channel, method, None, b"not-json")

    # Assert
    mock_use_case.execute_batch.assert_not_called()
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=False)
    channel.basic_ack.assert_not_called()


def test_handle_message_store_unavailable_nacks_with_requeue(batch_handler, delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    handler, mock_use_case = batch_handler
    mock_use_case.execute_batch.side_effect = RecommendationStoreUnavailable("db down")

    # Act
    handler.handle_message(channel, method, None, _valid_body())

    # Assert
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=True)
    channel.basic_ack.assert_not_called()


def test_handle_message_unexpected_error_nacks_with_requeue(batch_handler, delivery_mocks):
    # Arrange
    channel, method = delivery_mocks
    handler, mock_use_case = batch_handler
    mock_use_case.execute_batch.side_effect = RuntimeError("boom")

    # Act
    handler.handle_message(channel, method, None, _valid_body())

    # Assert
    channel.basic_nack.assert_called_once_with(delivery_tag=42, requeue=True)
