from unittest.mock import Mock

from application.dto.processed_glucose_message_dto import ProcessedGlucoseMessageDto
from application.usecase.process_incoming_processed_glucose_message_usecase import (
    ProcessIncomingProcessedGlucoseMessageUseCase,
)


def test_execute_delegates_to_predict_value():
    mock_service = Mock()
    usecase = ProcessIncomingProcessedGlucoseMessageUseCase(mock_service)
    message = ProcessedGlucoseMessageDto(patient_id="patient-1", study_id="study-1")

    usecase.execute(message)

    mock_service.predict_value.assert_called_once_with(message)
