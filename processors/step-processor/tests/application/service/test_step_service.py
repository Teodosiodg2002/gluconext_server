from datetime import datetime
from unittest.mock import Mock

from application.service.step_service import StepService
from domain.model.criteria import Criteria
from domain.model.step_record import StepRecord


def test_get_step_data():
    # Arrange
    mock_repo = Mock()
    criteria = Criteria(patient_id="123", study_id="456")
    expected = [
        StepRecord(
            patient_id="123",
            study_id="456",
            step_count=5000,
            unit="count",
            measured_at=datetime.now(),
        )
    ]
    mock_repo.fetch.return_value = expected

    service = StepService(mock_repo, Mock())
    # Act
    result = service.get_step_data(criteria)

    # Assert
    assert result == expected
    mock_repo.fetch.assert_called_once_with(criteria)


def test_save_step_data():
    # Arrange
    mock_repo = Mock()
    record = StepRecord(
        patient_id="123",
        study_id="456",
        step_count=12000,
        unit="count",
        measured_at=datetime.now(),
    )
    mock_repo.save_batch.return_value = [record]
    mock_pub = Mock()

    service = StepService(mock_repo, mock_pub)
    # Act
    result = service.save_step_data(record)

    # Assert
    assert result == record
    mock_repo.save_batch.assert_called_once_with([record])
    mock_pub.publish.assert_called_once_with(record)
