# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from unittest.mock import Mock

from application.dto.processed_glucose_message_dto import ProcessedGlucoseMessageDto
from application.usecase.process_incoming_processed_glucose_message_usecase import (
    ProcessIncomingProcessedGlucoseMessageUseCase,
)


def test_execute_delegates_to_predict_values_batch():
    # Arrange
    mock_service = Mock()
    usecase = ProcessIncomingProcessedGlucoseMessageUseCase(mock_service)
    message = ProcessedGlucoseMessageDto(patient_id="patient-1", study_id="study-1")

    # Act
    usecase.execute(message)

    # Assert
    mock_service.predict_values_batch.assert_called_once_with([message])


def test_execute_batch_delegates_to_predict_values_batch():
    # Arrange
    mock_service = Mock()
    usecase = ProcessIncomingProcessedGlucoseMessageUseCase(mock_service)
    messages = [
        ProcessedGlucoseMessageDto(patient_id="patient-1", study_id="study-1"),
        ProcessedGlucoseMessageDto(patient_id="patient-2", study_id="study-2"),
    ]

    # Act
    usecase.execute_batch(messages)

    # Assert
    mock_service.predict_values_batch.assert_called_once_with(messages)
