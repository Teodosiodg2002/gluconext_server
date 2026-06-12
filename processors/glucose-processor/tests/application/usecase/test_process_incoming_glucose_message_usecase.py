from datetime import datetime, timezone
from unittest.mock import Mock

from application.dto.glucose_message_dto import GlucoseMessageDto
from application.usecase.process_incoming_glucose_message_usecase import (
    ProcessIncomingGlucoseMessageUseCase,
)


def test_execute_saves_and_publishes_via_service():
    # Arrange
    mock_service = Mock()
    usecase = ProcessIncomingGlucoseMessageUseCase(mock_service)
    message = GlucoseMessageDto(
        data_type="glucose",
        patient_id="123",
        study_id="456",
        measured_at=int(
            datetime(2026, 3, 14, 10, 0, 0, tzinfo=timezone.utc).timestamp() * 1_000_000
        ),
        source_id=1,
        event_id="evt-1",
        payload={"value": 120.5, "unit": "mg/dL"},
    )

    # Act
    usecase.execute(message)

    # Assert
    mock_service.save_glucose_data.assert_called_once()
    saved = mock_service.save_glucose_data.call_args[0][0]
    assert saved.patient_id == "123"
    assert saved.study_id == "456"
    assert saved.glucose_value == 120.5
