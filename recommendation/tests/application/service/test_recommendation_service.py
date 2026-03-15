from datetime import datetime, timezone
from unittest.mock import Mock

from application.service.recommendation_service import RecommendationService
from domain.model.recommendation_record import RecommendationRecord


def test_process_analytic_low_glucose():
    mock_repo = Mock()
    record = RecommendationRecord(
        "456", "123", 1, 50.0,
        "Glucosa baja. Considere tomar un snack o glucosa.",
        datetime.now(timezone.utc),
    )
    mock_repo.save.return_value = record

    service = RecommendationService(mock_repo)
    result = service.process_analytic("s1", "p1", 50.0, analytic_id=1)

    assert result == record
    mock_repo.save.assert_called_once()
    saved = mock_repo.save.call_args[0][0]
    assert saved.recommendation_text == "Glucosa baja. Considere tomar un snack o glucosa."


def test_process_analytic_high_glucose():
    mock_repo = Mock()
    record = RecommendationRecord(
        "456", "123", 1, 200.0,
        "Glucosa alta. Considere actividad ligera o ajuste de insulina según indicación médica.",
        datetime.now(timezone.utc),
    )
    mock_repo.save.return_value = record

    service = RecommendationService(mock_repo)
    result = service.process_analytic("456", "123", 200.0, analytic_id=1)

    saved = mock_repo.save.call_args[0][0]
    assert saved.recommendation_text == "Glucosa alta. Considere actividad ligera o ajuste de insulina según indicación médica."


def test_process_analytic_glucose_in_range():
    mock_repo = Mock()
    record = RecommendationRecord(
        "456", "123", 1, 120.0,
        "Glucosa en rango objetivo. Mantener hábitos actuales.",
        datetime.now(timezone.utc),
    )
    mock_repo.save.return_value = record

    service = RecommendationService(mock_repo)
    result = service.process_analytic("456", "123", 120.0, analytic_id=1)

    saved = mock_repo.save.call_args[0][0]
    assert saved.recommendation_text == "Glucosa en rango objetivo. Mantener hábitos actuales."


def test_process_analytic_exact_low_threshold():
    mock_repo = Mock()
    mock_repo.save.return_value = RecommendationRecord(
        "456", "123", 1, 70.0, "text", datetime.now(timezone.utc)
    )

    service = RecommendationService(mock_repo)
    service.process_analytic("456", "123", 70.0, analytic_id=1)

    saved = mock_repo.save.call_args[0][0]
    assert "rango objetivo" in saved.recommendation_text


def test_get_latest_recommendation():
    mock_repo = Mock()
    record = RecommendationRecord(
        "456", "123", 1, 120.0, "text", __import__("datetime").datetime.now(), id=1
    )
    mock_repo.find_latest.return_value = record

    service = RecommendationService(mock_repo)
    result = service.get_latest_recommendation("456", "123")

    assert result == record
    mock_repo.find_latest.assert_called_once_with("456", "123")


def test_get_latest_recommendation_returns_none_when_not_found():
    mock_repo = Mock()
    mock_repo.find_latest.return_value = None

    service = RecommendationService(mock_repo)
    result = service.get_latest_recommendation("456", "123")

    assert result is None


def test_process_analytic_above_high_threshold():
    mock_repo = Mock()
    mock_repo.save.return_value = RecommendationRecord(
        "456", "123", 1, 181.0, "text", datetime.now(timezone.utc)
    )

    service = RecommendationService(mock_repo)
    service.process_analytic("456", "123", 181.0, analytic_id=1)

    saved = mock_repo.save.call_args[0][0]
    assert "alta" in saved.recommendation_text
