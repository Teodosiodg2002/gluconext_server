from datetime import datetime
from unittest.mock import Mock
from uuid import UUID

from application.dto.processed_glucose_message_dto import ProcessedGlucoseMessageDto
from application.service.analytics_service import AnalyticsService
from domain.model.analytic_record import AnalyticRecord
from domain.model.criteria import Criteria
from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.out.dto.data_search_response import DataSearchResponse


def test_get_analytics_data():
    # Arrange
    mock_analytics_repo = Mock()
    mock_data_source = Mock()
    mock_publisher = Mock()
    criteria = Criteria(patient_id="123", study_id="456")
    expected = [AnalyticRecord("456", "123", "stable")]
    mock_analytics_repo.fetch.return_value = expected

    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    # Act
    result = service.get_analytics_data(criteria)

    # Assert
    assert result == expected
    mock_analytics_repo.fetch.assert_called_once_with(criteria)


def test_get_analytics_data_uses_analytics_repository():
    # Arrange
    mock_analytics_repo = Mock()
    mock_data_source = Mock()
    mock_publisher = Mock()
    criteria = Criteria(patient_id="123", study_id="456")
    mock_analytics_repo.fetch.return_value = []

    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    # Act
    service.get_analytics_data(criteria)

    # Assert
    mock_analytics_repo.fetch.assert_called_once_with(criteria)


def test_predict_value_returns_none_when_less_than_2_records():
    # Arrange
    mock_data_source = Mock()
    mock_analytics_repo = Mock()
    mock_publisher = Mock()
    ts = datetime(2025, 1, 1, 12, 0, 0)
    data = DataSearchResponse(
        data=[
            GlucoseRecord(glucose_value=100.0, measured_at=ts),
        ],
    )
    mock_data_source.search_data_batch.return_value = [data]

    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    msg = ProcessedGlucoseMessageDto(study_id="456", patient_id="123")
    # Act
    result = service.predict_value(msg)

    # Assert
    assert result is None
    mock_analytics_repo.save_batch.assert_not_called()
    mock_publisher.publish.assert_not_called()


def test_predict_value_saves_and_publishes_stable_trend():
    # Arrange
    mock_data_source = Mock()
    mock_analytics_repo = Mock()
    mock_publisher = Mock()
    t0 = datetime(2025, 1, 1, 12, 0, 0)
    t1 = datetime(2025, 1, 1, 12, 30, 0)
    data = DataSearchResponse(
        data=[
            GlucoseRecord(glucose_value=100.0, measured_at=t0),
            GlucoseRecord(glucose_value=102.0, measured_at=t1),
        ],
    )
    mock_data_source.search_data_batch.return_value = [data]
    saved_record = AnalyticRecord(
        "456",
        "123",
        "stable",
        id=UUID("550e8400-e29b-41d4-a716-446655440003"),
    )
    mock_analytics_repo.save_batch.return_value = [saved_record]

    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    msg = ProcessedGlucoseMessageDto(study_id="456", patient_id="123")
    # Act
    result = service.predict_value(msg)

    # Assert
    assert result == saved_record
    assert result.trend == "stable"
    mock_analytics_repo.save_batch.assert_called_once()
    saved = mock_analytics_repo.save_batch.call_args[0][0][0]
    assert saved.trend == "stable"
    mock_publisher.publish.assert_called_once_with(saved_record)


def test_predict_value_does_not_publish_when_save_returns_none():
    # Arrange
    mock_data_source = Mock()
    mock_analytics_repo = Mock()
    mock_publisher = Mock()
    t0 = datetime(2025, 1, 1, 12, 0, 0)
    t1 = datetime(2025, 1, 1, 12, 30, 0)
    data = DataSearchResponse(
        data=[
            GlucoseRecord(glucose_value=100.0, measured_at=t0),
            GlucoseRecord(glucose_value=105.0, measured_at=t1),
        ],
    )
    mock_data_source.search_data_batch.return_value = [data]
    mock_analytics_repo.save_batch.return_value = []

    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    msg = ProcessedGlucoseMessageDto(study_id="456", patient_id="123")
    # Act
    result = service.predict_value(msg)

    # Assert
    assert result is None
    mock_publisher.publish.assert_not_called()


def test_predict_values_batch_skips_insufficient_data_and_publishes_saved():
    # Arrange
    mock_data_source = Mock()
    mock_analytics_repo = Mock()
    mock_publisher = Mock()
    t0 = datetime(2025, 1, 1, 12, 0, 0)
    t1 = datetime(2025, 1, 1, 12, 30, 0)
    insufficient = DataSearchResponse(
        data=[GlucoseRecord(glucose_value=100.0, measured_at=t0)],
    )
    sufficient = DataSearchResponse(
        data=[
            GlucoseRecord(glucose_value=100.0, measured_at=t0),
            GlucoseRecord(glucose_value=102.0, measured_at=t1),
        ],
    )
    mock_data_source.search_data_batch.return_value = [insufficient, sufficient]
    saved_record = AnalyticRecord(
        "456",
        "123",
        "stable",
        id=UUID("550e8400-e29b-41d4-a716-446655440003"),
    )
    mock_analytics_repo.save_batch.return_value = [saved_record]

    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    messages = [
        ProcessedGlucoseMessageDto(study_id="456", patient_id="123"),
        ProcessedGlucoseMessageDto(study_id="789", patient_id="456"),
    ]
    # Act
    result = service.predict_values_batch(messages)

    # Assert
    assert result == [saved_record]
    mock_analytics_repo.save_batch.assert_called_once()
    saved_records = mock_analytics_repo.save_batch.call_args[0][0]
    assert len(saved_records) == 1
    assert saved_records[0].trend == "stable"
    mock_publisher.publish.assert_called_once_with(saved_record)


def test_save_analytic():
    # Arrange
    mock_data_source = Mock()
    mock_analytics_repo = Mock()
    mock_publisher = Mock()
    record = AnalyticRecord("456", "123", "stable")
    mock_analytics_repo.save.return_value = record

    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    # Act
    result = service.save_analytic(record)

    # Assert
    assert result == record
    mock_analytics_repo.save.assert_called_once_with(record)
