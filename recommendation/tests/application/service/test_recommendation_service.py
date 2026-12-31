from datetime import datetime, timedelta, timezone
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


# TFM (US #7, tarea #14): un solo aviso cuando varias predicciones dicen lo mismo. Todo inventado.
_NOW = datetime(2026, 12, 31, 11, 25, 55)
_LINEAR = UUID("550e8400-e29b-41d4-a716-446655440061")
_MODEL = UUID("550e8400-e29b-41d4-a716-446655440062")
_MEAN = UUID("550e8400-e29b-41d4-a716-446655440063")
_OTHER_PATIENT = UUID("550e8400-e29b-41d4-a716-446655440064")
_OTHER_STUDY = UUID("550e8400-e29b-41d4-a716-446655440065")


def _warning(analytic_id, text="Glucosa alta", seconds=0, patient=_PID, study=_SID):
    return RecommendationRecord(
        study, patient, analytic_id, 190.0, text, _NOW + timedelta(seconds=seconds)
    )


def _shown(*stored):
    """Los avisos que se enseñan si en la base de datos están estos."""
    mock_repo = Mock()
    mock_repo.fetch.return_value = list(stored)
    return RecommendationService(mock_repo).get_recommendations(Criteria())


def test_predictions_that_agree_give_one_warning_with_all_of_them():
    shown = _shown(_warning(_LINEAR), _warning(_MODEL), _warning(_MEAN, seconds=3))

    assert [record.analytic_ids for record in shown] == [[_LINEAR, _MODEL, _MEAN]]
    assert shown[0].analytic_id == _LINEAR
    assert shown[0].created_at == _NOW


def test_one_prediction_is_enough():
    assert [record.analytic_ids for record in _shown(_warning(_LINEAR, "Glucosa baja"))] == [
        [_LINEAR]
    ]


def test_high_and_low_are_not_joined():
    shown = _shown(_warning(_LINEAR, "Glucosa baja"), _warning(_MODEL, "Glucosa alta"))

    assert [(record.recommendation_text, record.analytic_ids) for record in shown] == [
        ("Glucosa baja", [_LINEAR]),
        ("Glucosa alta", [_MODEL]),
    ]


def test_two_patients_or_two_studies_are_not_joined():
    shown = _shown(
        _warning(_LINEAR),
        _warning(_MODEL, patient=_OTHER_PATIENT),
        _warning(_MEAN, study=_OTHER_STUDY),
    )

    assert [record.analytic_ids for record in shown] == [[_LINEAR], [_MODEL], [_MEAN]]


def test_next_reading_can_warn_again():
    # La siguiente llega cinco minutos después y la glucosa sigue alta.
    shown = _shown(
        _warning(_LINEAR), _warning(_MODEL), _warning(_MEAN, seconds=300), _warning(_LINEAR, seconds=301)
    )

    assert [record.analytic_ids for record in shown] == [[_LINEAR, _MODEL], [_MEAN, _LINEAR]]


def test_the_minute_counts_from_the_first_warning():
    # Si contara desde el último, un aviso cada 40 segundos no volvería a salir nunca.
    shown = _shown(*(_warning(_LINEAR, seconds=seconds) for seconds in (0, 40, 59, 60, 80)))

    assert [(record.created_at - _NOW).seconds for record in shown] == [0, 60]


def test_joins_them_whatever_order_the_database_returns():
    shown = _shown(_warning(_MEAN, seconds=300), _warning(_MODEL, seconds=1), _warning(_LINEAR))

    assert [record.analytic_ids for record in shown] == [[_LINEAR, _MODEL], [_MEAN]]


def test_warning_without_prediction_is_still_shown():
    assert [record.analytic_ids for record in _shown(_warning(None))] == [[]]


def test_every_prediction_is_still_stored():
    mock_repo = Mock()

    RecommendationService(mock_repo).process_analytics_batch([_msg(198.84), _msg(189.16)])

    assert [record.predicted_value for record in mock_repo.save_batch.call_args[0][0]] == [198.84, 189.16]
