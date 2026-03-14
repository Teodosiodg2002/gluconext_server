from datetime import datetime

from domain.model.criteria import Criteria


def test_criteria_crea_con_valores_opcionales():
    criteria = Criteria()

    assert criteria.patient_id is None
    assert criteria.study_id is None
    assert criteria.start_date is None
    assert criteria.end_date is None


def test_criteria_crea_con_todos_los_valores():
    start = datetime(2025, 1, 1)
    end = datetime(2025, 3, 14)
    criteria = Criteria(patient_id="p1", study_id="s1", start_date=start, end_date=end)

    assert criteria.patient_id == "p1"
    assert criteria.study_id == "s1"
    assert criteria.start_date == start
    assert criteria.end_date == end
