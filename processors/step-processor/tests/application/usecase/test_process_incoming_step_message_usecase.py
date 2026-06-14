from datetime import datetime, timezone
from unittest.mock import Mock

from application.dto.step_message_dto import StepMessageDto
from application.usecase.process_incoming_step_message_usecase import (
    ProcessIncomingStepMessageUseCase,
)


def test_execute_saves_via_service():
    # Arrange
    mock_service = Mock()
    usecase = ProcessIncomingStepMessageUseCase(mock_service)
    message = StepMessageDto(
        patient_id="123",
        study_id="456",
        measured_at=int(
            datetime(2026, 3, 14, 10, 0, 0, tzinfo=timezone.utc).timestamp() * 1000
        ),
        source_id=1,
        event_id="evt-1",
        payload={"steps": 5000, "unit": "count"},
    )

    # Act
    usecase.execute(message)

    # Assert
    mock_service.save_step_data.assert_called_once()
    saved = mock_service.save_step_data.call_args[0][0]
    assert saved.patient_id == "123"
    assert saved.step_count == 5000
