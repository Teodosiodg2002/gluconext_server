from datetime import datetime
from unittest.mock import Mock

from application.service.glucose_service import GlucoseService
from domain.model.criteria import Criteria
from domain.model.glucose_record import GlucoseRecord


def test_get_glucose_data():
    # Arrange
    mock_repo = Mock()
    mock_processed = Mock()
    criteria = Criteria(patient_id="123", study_id="456")
    expected = [GlucoseRecord("123", "456", 100.0, "mg/dL", datetime.now())]
    mock_repo.fetch.return_value = expected

    service = GlucoseService(mock_repo, mock_processed)
    # Act
    result = service.get_glucose_data(criteria)

    # Assert
    assert result == expected
    mock_repo.fetch.assert_called_once_with(criteria)


def test_save_glucose_data_redondea_guarda_y_publica_si_guardado():
    # Arrange
    mock_repo = Mock()
    mock_processed = Mock()
    record = GlucoseRecord("p1", "s1", 120.5, "mg/dL", datetime(2025, 3, 14, 10, 7, 30))
    saved_record = GlucoseRecord(
        "p1", "s1", 120.5, "mg/dL", record.measured_at,
        measured_at_rounded=datetime(2025, 3, 14, 10, 0, 0),
    )
    mock_repo.save_batch.return_value = [saved_record]

    service = GlucoseService(mock_repo, mock_processed)
    # Act
    result = service.save_glucose_data(record)

    # Assert
    mock_repo.save_batch.assert_called_once()
    mock_processed.publish.assert_called_once_with(saved_record)
    assert result.measured_at_rounded is not None


def test_save_glucose_data_does_not_publish_when_save_returns_none():
    # Arrange
    mock_repo = Mock()
    mock_processed = Mock()
    record = GlucoseRecord("123", "456", 120.5, "mg/dL", datetime.now())
    mock_repo.save_batch.return_value = []

    service = GlucoseService(mock_repo, mock_processed)
    # Act
    service.save_glucose_data(record)

    # Assert
    mock_processed.publish.assert_not_called()


def test_round_glucose_data_rounds_to_quarter_hour():
    # Arrange
    mock_repo = Mock()
    mock_processed = Mock()
    # 10:06:00 -> rounds to 10:00
    record = GlucoseRecord("123", "456", 100.0, "mg/dL", datetime(2025, 3, 14, 10, 6, 0))
    mock_repo.save.return_value = record

    service = GlucoseService(mock_repo, mock_processed)
    # Act
    result = service.round_glucose_data(record)

    # Assert
    assert result.measured_at_rounded == datetime(2025, 3, 14, 10, 0, 0)


def test_round_glucose_data_rounds_to_next_hour_when_rounded_seconds_3600():
    # Arrange
    mock_repo = Mock()
    mock_processed = Mock()
    # 10:52:30 -> rounds to 11:00
    record = GlucoseRecord("123", "456", 100.0, "mg/dL", datetime(2025, 3, 14, 10, 52, 30))
    mock_repo.save.return_value = record

    service = GlucoseService(mock_repo, mock_processed)
    # Act
    result = service.round_glucose_data(record)

    # Assert
    assert result.measured_at_rounded == datetime(2025, 3, 14, 11, 0, 0)
