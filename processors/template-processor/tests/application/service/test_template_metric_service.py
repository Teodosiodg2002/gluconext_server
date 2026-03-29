from datetime import datetime
from unittest.mock import Mock

from application.service.template_metric_service import TemplateMetricService
from domain.model.criteria import Criteria
from domain.model.template_metric_record import TemplateMetricRecord


def test_get_template_metric_data():
    mock_repo = Mock()
    criteria = Criteria(patient_id="123", study_id="456")
    expected = [
        TemplateMetricRecord(
            patient_id="123",
            study_id="456",
            measure_value=1.5,
            measured_at=datetime.now(),
        )
    ]
    mock_repo.fetch.return_value = expected

    service = TemplateMetricService(mock_repo)
    result = service.get_template_metric_data(criteria)

    assert result == expected
    mock_repo.fetch.assert_called_once_with(criteria)


def test_save_template_metric_data():
    mock_repo = Mock()
    record = TemplateMetricRecord(
        patient_id="123",
        study_id="456",
        measure_value=2.25,
        measured_at=datetime.now(),
    )
    mock_repo.save.return_value = record

    service = TemplateMetricService(mock_repo)
    result = service.save_template_metric_data(record)

    assert result == record
    mock_repo.save.assert_called_once_with(record)
