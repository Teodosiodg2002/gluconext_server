# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from datetime import datetime

from domain.model.criteria import Criteria


def test_criteria_create_with_optional_values():
    # Arrange
    # Act
    criteria = Criteria()

    # Assert
    assert criteria.patient_id is None
    assert criteria.study_id is None
    assert criteria.start_date is None
    assert criteria.end_date is None


def test_criteria_create_with_all_values():
    # Arrange
    start = datetime(2025, 1, 1)
    end = datetime(2025, 3, 14)
    # Act
    criteria = Criteria(patient_id="123", study_id="456", start_date=start, end_date=end)

    # Assert
    assert criteria.patient_id == "123"
    assert criteria.study_id == "456"
    assert criteria.start_date == start
    assert criteria.end_date == end
