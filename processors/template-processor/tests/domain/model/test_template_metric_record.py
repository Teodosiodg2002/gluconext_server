from datetime import datetime, timezone
from uuid import UUID

from domain.model.template_metric_record import TemplateMetricRecord

_TID = UUID("550e8400-e29b-41d4-a716-446655440030")


def test_template_metric_record_correct_values():
    record = TemplateMetricRecord(
        patient_id="123",
        study_id="456",
        measure_value=98.6,
        measured_at=datetime(2026, 3, 14, 10, 0, 0),
    )
    assert record.patient_id == "123"
    assert record.study_id == "456"
    assert record.measure_value == 98.6
    assert record.measured_at == datetime(2026, 3, 14, 10, 0, 0)
    assert record.processed_at is None
    assert record.id is None


def test_template_metric_record_to_dict():
    record = TemplateMetricRecord(
        id=_TID,
        processed_at=datetime(2026, 3, 14, 10, 0, 1),
        measured_at=datetime(2026, 3, 14, 10, 0, 0),
        patient_id="123",
        study_id="456",
        measure_value=42.5,
    )
    assert record.to_dict() == {
        "id": str(_TID),
        "processed_at": datetime(2026, 3, 14, 10, 0, 1)
        .replace(tzinfo=timezone.utc)
        .timestamp()
        * 1000,
        "measured_at": datetime(2026, 3, 14, 10, 0, 0)
        .replace(tzinfo=timezone.utc)
        .timestamp()
        * 1000,
        "patient_id": "123",
        "study_id": "456",
        "measure_value": 42.5,
    }
