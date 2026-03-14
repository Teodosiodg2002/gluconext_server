from datetime import datetime

from infrastructure.adapter.entry.dto.glucose_search_request import GlucoseSearchRequest
from infrastructure.adapter.entry.mapper.glucose_search_mapper import GlucoseSearchMapper


def test_to_model():
    # Arrange
    start = datetime(2025, 1, 1, 0, 0, 0)
    end = datetime(2025, 3, 14, 23, 59, 59)
    request = GlucoseSearchRequest(
        patientId="123",
        studyId="456",
        startDate=start,
        endDate=end,
    )
    # Act
    mapper = GlucoseSearchMapper()
    criteria = mapper.to_model(request)

    # Assert
    assert criteria.patient_id == "123"
    assert criteria.study_id == "456"
    assert criteria.start_date == start
    assert criteria.end_date == end


def test_to_model_with_optional_values():
    # Arrange
    request = GlucoseSearchRequest()
    mapper = GlucoseSearchMapper()
    
    # Act
    criteria = mapper.to_model(request)

    # Assert
    assert criteria.patient_id is None
    assert criteria.study_id is None
    assert criteria.start_date is None
    assert criteria.end_date is None