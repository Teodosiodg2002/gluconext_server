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
    expected = [AnalyticRecord("456", "123", 100.0)]
    mock_analytics_repo.fetch.return_value = expected

    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    # Act
    result = service.get_analytics_data(criteria)

    # Assert
    assert result == expected
    mock_analytics_repo.fetch.assert_called_once_with(criteria)


def test_predict_value_returns_none_when_less_than_8_records():
    # Arrange
    mock_data_source = Mock()
    mock_analytics_repo = Mock()
    mock_publisher = Mock()
    ts = datetime(2025, 1, 1, 12, 0, 0)
    data = DataSearchResponse(
        data=[
            GlucoseRecord(glucose_value=100.0, measured_at_rounded=ts),
        ]
        * 7,
    )
    mock_data_source.search_data_batch.return_value = [data]
    msg = ProcessedGlucoseMessageDto(patient_id="123", study_id="456")

    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    # Act
    result = service.predict_value(msg)

    # Assert
    assert result is None
    mock_analytics_repo.save_batch.assert_not_called()
    mock_publisher.publish.assert_not_called()


def test_predict_value_linear_model_saves_and_publishes():
    # Arrange
    mock_data_source = Mock()
    mock_analytics_repo = Mock()
    mock_publisher = Mock()
    ts = datetime(2025, 1, 1, 12, 0, 0)
    data = DataSearchResponse(
        data=[
            GlucoseRecord(glucose_value=float(v), measured_at_rounded=ts)
            for v in (100, 110, 120, 130, 140, 150, 160, 170)
        ],
    )
    mock_data_source.search_data_batch.return_value = [data]
    saved_record = AnalyticRecord(
        "456",
        "123",
        178.81,
        id=UUID("550e8400-e29b-41d4-a716-446655440003"),
    )
    mock_analytics_repo.save_batch.return_value = [saved_record]
    msg = ProcessedGlucoseMessageDto(patient_id="123", study_id="456")

    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    # Act
    result = service.predict_value(msg)

    # Assert
    assert result == saved_record
    assert result.predicted_value == 178.81
    mock_data_source.search_data_batch.assert_called_once()
    queries = mock_data_source.search_data_batch.call_args[0][0]
    assert len(queries) == 1
    assert queries[0].study_id == "456"
    assert queries[0].patient_id == "123"
    mock_analytics_repo.save_batch.assert_called_once()
    saved_arg = mock_analytics_repo.save_batch.call_args[0][0][0]
    assert saved_arg.predicted_value == 178.81
    mock_publisher.publish.assert_called_once_with(saved_record)


def test_predict_value_does_not_publish_when_save_returns_none():
    # Arrange
    mock_data_source = Mock()
    mock_analytics_repo = Mock()
    mock_publisher = Mock()
    ts = datetime(2025, 1, 1, 12, 0, 0)
    data = DataSearchResponse(
        data=[
            GlucoseRecord(glucose_value=100.0, measured_at_rounded=ts),
        ]
        * 8,
    )
    mock_data_source.search_data_batch.return_value = [data]
    mock_analytics_repo.save_batch.return_value = []
    msg = ProcessedGlucoseMessageDto(patient_id="123", study_id="456")

    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    # Act
    result = service.predict_value(msg)

    # Assert
    assert result is None
    mock_publisher.publish.assert_not_called()


def test_predict_values_batch_saves_and_publishes_multiple():
    # Arrange
    mock_data_source = Mock()
    mock_analytics_repo = Mock()
    mock_publisher = Mock()
    ts = datetime(2025, 1, 1, 12, 0, 0)
    data = DataSearchResponse(
        data=[
            GlucoseRecord(glucose_value=float(v), measured_at_rounded=ts)
            for v in (100, 110, 120, 130, 140, 150, 160, 170)
        ],
    )
    mock_data_source.search_data_batch.return_value = [data, data]
    saved_records = [
        AnalyticRecord(
            "456",
            "123",
            178.81,
            id=UUID("550e8400-e29b-41d4-a716-446655440003"),
        ),
        AnalyticRecord(
            "789",
            "456",
            178.81,
            id=UUID("550e8400-e29b-41d4-a716-446655440004"),
        ),
    ]
    mock_analytics_repo.save_batch.return_value = saved_records
    messages = [
        ProcessedGlucoseMessageDto(patient_id="123", study_id="456"),
        ProcessedGlucoseMessageDto(patient_id="456", study_id="789"),
    ]

    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    # Act
    result = service.predict_values_batch(messages)

    # Assert
    assert result == saved_records
    mock_analytics_repo.save_batch.assert_called_once()
    assert len(mock_analytics_repo.save_batch.call_args[0][0]) == 2
    assert mock_publisher.publish.call_count == 2


def test_save_analytic():
    # Arrange
    mock_data_source = Mock()
    mock_analytics_repo = Mock()
    mock_publisher = Mock()
    record = AnalyticRecord("456", "123", 120.0)
    mock_analytics_repo.save.return_value = record

    service = AnalyticsService(mock_data_source, mock_analytics_repo, mock_publisher)
    # Act
    result = service.save_analytic(record)

    # Assert
    assert result == record
    mock_analytics_repo.save.assert_called_once_with(record)
