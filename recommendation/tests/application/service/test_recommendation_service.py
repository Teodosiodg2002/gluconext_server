from datetime import datetime, timezone
from unittest.mock import Mock
from uuid import UUID

from application.dto.recommendation_message_dto import RecommendationMessageDto
from application.service.recommendation_service import RecommendationService
from domain.model.criteria import Criteria
from domain.model.recommendation_record import RecommendationRecord

_SID = UUID("550e8400-e29b-41d4-a716-446655440001")
_PID = UUID("550e8400-e29b-41d4-a716-446655440002")
_AID = UUID("550e8400-e29b-41d4-a716-446655440050")


def _msg(predicted_value: float) -> RecommendationMessageDto:
    return RecommendationMessageDto(
        study_id=str(_SID),
        patient_id=str(_PID),
        predicted_value=predicted_value,
        analytic_id=str(_AID),
    )


def test_process_analytic_low_glucose():
    # Arrange
    mock_repo = Mock()
    record = RecommendationRecord(
        _SID,
        _PID,
        _AID,
        50.0,
        "Glucosa baja. Considere tomar un snack o glucosa.",
        datetime.now(timezone.utc),
    )
    mock_repo.save_batch.return_value = [record]

    service = RecommendationService(mock_repo)
    # Act
    service.process_analytic(_msg(50.0))

    # Assert
    mock_repo.save_batch.assert_called_once()
    saved = mock_repo.save_batch.call_args[0][0][0]
    assert saved.recommendation_text == "Glucosa baja. Considere tomar un snack o glucosa."


def test_process_analytic_high_glucose():
    # Arrange
    mock_repo = Mock()
    record = RecommendationRecord(
        _SID,
        _PID,
        _AID,
        200.0,
        "Glucosa alta. Considere actividad ligera o ajuste de insulina según indicación médica.",
        datetime.now(timezone.utc),
    )
    mock_repo.save_batch.return_value = [record]

    service = RecommendationService(mock_repo)

    # Act
    service.process_analytic(_msg(200.0))

    # Assert
    saved = mock_repo.save_batch.call_args[0][0][0]
    assert saved.recommendation_text == (
        "Glucosa alta. Considere actividad ligera o ajuste de insulina según indicación médica."
    )


def test_process_analytic_glucose_in_range_no_save():
    # Arrange
    """Valores estrictamente entre 70 y 180: el servicio no persiste recomendación."""
    mock_repo = Mock()
    service = RecommendationService(mock_repo)
    # Act
    service.process_analytic(_msg(120.0))

    # Assert
    mock_repo.save_batch.assert_not_called()


def test_process_analytic_exact_low_threshold():
    # Arrange
    mock_repo = Mock()
    mock_repo.save_batch.return_value = [
        RecommendationRecord(_SID, _PID, _AID, 70.0, "text", datetime.now(timezone.utc))
    ]

    service = RecommendationService(mock_repo)

    # Act
    service.process_analytic(_msg(70.0))

    # Assert
    saved = mock_repo.save_batch.call_args[0][0][0]
    assert "rango objetivo" in saved.recommendation_text


def test_process_analytics_batch_skips_in_range_and_saves_out_of_range():
    # Arrange
    mock_repo = Mock()
    service = RecommendationService(mock_repo)

    # Act
    service.process_analytics_batch([_msg(120.0), _msg(50.0), _msg(200.0)])

    # Assert
    mock_repo.save_batch.assert_called_once()
    saved_records = mock_repo.save_batch.call_args[0][0]
    assert len(saved_records) == 2
    assert saved_records[0].predicted_value == 50.0
    assert saved_records[1].predicted_value == 200.0


def test_process_analytics_batch_all_in_range_no_save():
    # Arrange
    mock_repo = Mock()
    service = RecommendationService(mock_repo)

    # Act
    service.process_analytics_batch([_msg(100.0), _msg(150.0)])

    # Assert
    mock_repo.save_batch.assert_not_called()


def test_get_latest_recommendation():
    # Arrange
    mock_repo = Mock()
    rid = UUID("550e8400-e29b-41d4-a716-446655440051")
    record = RecommendationRecord(
        _SID,
        _PID,
        _AID,
        120.0,
        "text",
        datetime.now(timezone.utc),
        id=rid,
    )
    mock_repo.find_latest.return_value = record

    service = RecommendationService(mock_repo)
    criteria = Criteria(study_id=str(_SID), patient_id=str(_PID))
    # Act
    result = service.get_latest_recommendation(criteria)

    # Assert
    assert result == record
    mock_repo.find_latest.assert_called_once_with(criteria)


def test_get_latest_recommendation_returns_none_when_not_found():
    # Arrange
    mock_repo = Mock()
    mock_repo.find_latest.return_value = None

    service = RecommendationService(mock_repo)
    # Act
    result = service.get_latest_recommendation(
        Criteria(study_id=str(_SID), patient_id=str(_PID))
    )

    # Assert
    assert result is None


def test_process_analytic_above_high_threshold():
    # Arrange
    mock_repo = Mock()
    mock_repo.save_batch.return_value = [
        RecommendationRecord(_SID, _PID, _AID, 181.0, "text", datetime.now(timezone.utc))
    ]

    service = RecommendationService(mock_repo)
    service.process_analytic(_msg(181.0))

    # Act
    saved = mock_repo.save_batch.call_args[0][0][0]
    # Assert
    assert "alta" in saved.recommendation_text
