from unittest.mock import Mock

from application.dto.recommendation_message_dto import RecommendationMessageDto
from application.usecase.process_incoming_recommendation_message_usecase import (
    ProcessIncomingRecommendationMessageUseCase,
)


def _message(predicted_value: float = 110.0) -> RecommendationMessageDto:
    return RecommendationMessageDto(
        study_id="study-1",
        patient_id="patient-1",
        predicted_value=predicted_value,
        analytic_id="analytic-1",
    )


def test_execute_delegates_to_process_analytics_batch():
    # Arrange
    mock_service = Mock()
    usecase = ProcessIncomingRecommendationMessageUseCase(mock_service)
    message = _message()

    # Act
    usecase.execute(message)

    # Assert
    mock_service.process_analytics_batch.assert_called_once_with([message])


def test_execute_batch_delegates_to_process_analytics_batch():
    # Arrange
    mock_service = Mock()
    usecase = ProcessIncomingRecommendationMessageUseCase(mock_service)
    messages = [_message(50.0), _message(200.0)]

    # Act
    usecase.execute_batch(messages)

    # Assert
    mock_service.process_analytics_batch.assert_called_once_with(messages)
