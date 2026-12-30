# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, sin cambios.
from datetime import datetime

from infrastructure.adapter.entry.dto.analytics_search_request import AnalyticsSearchRequest
from infrastructure.adapter.entry.mapper.analytics_search_mapper import AnalyticsSearchMapper


def test_to_model():
    # Arrange
    start = datetime(2025, 1, 1, 0, 0, 0)
    end = datetime(2025, 3, 14, 23, 59, 59)
    request = AnalyticsSearchRequest(
        patientId="123",
        studyId="456",
        startDate=start,
        endDate=end,
    )
    mapper = AnalyticsSearchMapper()
    # Act
    criteria = mapper.to_model(request)

    # Assert
    assert criteria.patient_id == "123"
    assert criteria.study_id == "456"
    assert criteria.start_date == start
    assert criteria.end_date == end


def test_to_model_with_optional_values():
    # Arrange
    request = AnalyticsSearchRequest()
    mapper = AnalyticsSearchMapper()
    # Act
    criteria = mapper.to_model(request)

    # Assert
    assert criteria.patient_id is None
    assert criteria.study_id is None
    assert criteria.start_date is None
    assert criteria.end_date is None
