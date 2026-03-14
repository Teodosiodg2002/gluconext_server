from datetime import datetime

from infrastructure.adapter.entry.dto.glucose_search_request import GlucoseSearchRequest
from infrastructure.adapter.entry.mapper.glucose_search_mapper import GlucoseSearchMapper


def test_to_model_convierte_request_a_criteria():
    start = datetime(2025, 1, 1, 0, 0, 0)
    end = datetime(2025, 3, 14, 23, 59, 59)
    request = GlucoseSearchRequest(
        patientId="p1",
        studyId="s1",
        startDate=start,
        endDate=end,
    )
    mapper = GlucoseSearchMapper()
    criteria = mapper.to_model(request)

    assert criteria.patient_id == "p1"
    assert criteria.study_id == "s1"
    assert criteria.start_date == start
    assert criteria.end_date == end


def test_to_model_con_valores_opcionales():
    request = GlucoseSearchRequest()
    mapper = GlucoseSearchMapper()
    criteria = mapper.to_model(request)

    assert criteria.patient_id is None
    assert criteria.study_id is None
    assert criteria.start_date is None
    assert criteria.end_date is None
