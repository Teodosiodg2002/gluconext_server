from datetime import datetime
from unittest.mock import Mock

from application.service.glucose_service import GlucoseService
from domain.model.criteria import Criteria
from domain.model.glucose_record import GlucoseRecord


def test_get_glucose_data():
    # Arrange
    mock_repo = Mock()
    mock_publisher = Mock()
    criteria = Criteria(patient_id="123", study_id="456")
    expected = [GlucoseRecord(patient_id="123", study_id="456", glucose_value=100.0, unit="mg/dL", measured_at=datetime.now())]
    mock_repo.fetch.return_value = expected

    # Act
    service = GlucoseService(mock_repo, mock_publisher)
    result = service.get_glucose_data(criteria)

    # Assert
    assert result == expected
    mock_repo.fetch.assert_called_once_with(criteria)


def test_save_glucose_data():
    # Arrange
    mock_repo = Mock()
    mock_publisher = Mock()
    record = GlucoseRecord(patient_id="123", study_id="456", glucose_value=120.5, unit="mg/dL", measured_at=datetime.now())
    mock_repo.save_batch.return_value = [record]

    # Act
    service = GlucoseService(mock_repo, mock_publisher)
    result = service.save_glucose_data(record)

    # Assert
    assert result == record
    mock_repo.save_batch.assert_called_once_with([record])
    mock_publisher.publish.assert_called_once_with(record)