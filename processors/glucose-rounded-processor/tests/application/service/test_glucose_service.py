from datetime import datetime
from unittest.mock import Mock

from application.service.glucose_service import GlucoseService
from domain.model.criteria import Criteria
from domain.model.glucose_record import GlucoseRecord


def test_get_glucose_data_delega_al_repository():
    mock_repo = Mock()
    mock_processed = Mock()
    criteria = Criteria(patient_id="p1", study_id="s1")
    expected = [GlucoseRecord("p1", "s1", 100.0, datetime.now())]
    mock_repo.fetch.return_value = expected

    service = GlucoseService(mock_repo, mock_processed)
    result = service.get_glucose_data(criteria)

    assert result == expected
    mock_repo.fetch.assert_called_once_with(criteria)


def test_save_glucose_data_redondea_guarda_y_publica_si_guardado():
    mock_repo = Mock()
    mock_processed = Mock()
    record = GlucoseRecord("p1", "s1", 120.5, datetime(2025, 3, 14, 10, 7, 30))
    saved_record = GlucoseRecord(
        "p1", "s1", 120.5, record.measured_at,
        measured_at_rounded=datetime(2025, 3, 14, 10, 0, 0),
    )
    mock_repo.save.return_value = saved_record

    service = GlucoseService(mock_repo, mock_processed)
    result = service.save_glucose_data(record)

    mock_repo.save.assert_called_once()
    mock_processed.publish.assert_called_once_with(saved_record)
    assert result.measured_at_rounded is not None


def test_save_glucose_data_no_publica_si_save_devuelve_none():
    mock_repo = Mock()
    mock_processed = Mock()
    record = GlucoseRecord("p1", "s1", 120.5, datetime.now())
    mock_repo.save.return_value = None

    service = GlucoseService(mock_repo, mock_processed)
    service.save_glucose_data(record)

    mock_processed.publish.assert_not_called()


def test_round_glucose_data_redondea_a_cuarto_de_hora():
    mock_repo = Mock()
    mock_processed = Mock()
    # 10:06:00 -> redondea a 10:00 (menos de 7.5 min del primer cuarto)
    record = GlucoseRecord("p1", "s1", 100.0, datetime(2025, 3, 14, 10, 6, 0))
    mock_repo.save.return_value = record

    service = GlucoseService(mock_repo, mock_processed)
    result = service.round_glucose_data(record)

    assert result.measured_at_rounded == datetime(2025, 3, 14, 10, 0, 0)


def test_round_glucose_data_redondea_a_siguiente_hora_cuando_rounded_seconds_3600():
    mock_repo = Mock()
    mock_processed = Mock()
    # 10:52:30 -> redondea a 11:00 (rounded_seconds = 3600)
    record = GlucoseRecord("p1", "s1", 100.0, datetime(2025, 3, 14, 10, 52, 30))
    mock_repo.save.return_value = record

    service = GlucoseService(mock_repo, mock_processed)
    result = service.round_glucose_data(record)

    assert result.measured_at_rounded == datetime(2025, 3, 14, 11, 0, 0)
