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
    mock_service.save_step_data_batch.assert_called_once()
    saved = mock_service.save_step_data_batch.call_args[0][0]
    assert len(saved) == 1
    assert saved[0].patient_id == "123"
    assert saved[0].step_count == 5000
