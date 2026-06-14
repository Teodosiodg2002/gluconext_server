from unittest.mock import Mock

from application.dto.recommendation_message_dto import RecommendationMessageDto
from application.usecase.process_incoming_recommendation_message_usecase import (
    ProcessIncomingRecommendationMessageUseCase,
)


def test_execute_delegates_to_process_analytic():
    # Arrange
    mock_service = Mock()
    usecase = ProcessIncomingRecommendationMessageUseCase(mock_service)
    message = RecommendationMessageDto(
        study_id="study-1",
        patient_id="patient-1",
        predicted_value=110.0,
        analytic_id="analytic-1",
    )

    # Act
    usecase.execute(message)

    # Assert
    mock_service.process_analytic.assert_called_once_with(message)
