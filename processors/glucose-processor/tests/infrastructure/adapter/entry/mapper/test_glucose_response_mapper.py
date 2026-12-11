from datetime import datetime, timezone
from uuid import UUID

from domain.model.glucose_record import GlucoseRecord
from infrastructure.adapter.entry.mapper.glucose_response_mapper import GlucoseResponseMapper

_GID = UUID("550e8400-e29b-41d4-a716-446655440002")


def test_to_response():
    # Arrange
    measured_at = datetime(2025, 3, 14, 10, 30, 0)
    record = GlucoseRecord(
        patient_id="123",
        study_id="456",
        glucose_value=120.5,
        unit="mg/dL",
        measured_at=measured_at,
        id=_GID,
    )
    # Act
    mapper = GlucoseResponseMapper()
    response = mapper.to_response(record)

    # Assert
    assert response.id == _GID
    assert response.patient_id == "123"
    assert response.study_id == "456"
    assert response.glucose_value == 120.5
    assert response.measured_at == int(
        measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000
    )

# TFM (US #2, tarea #5): una fila antigua sin unidad se devuelve con unit = None, sin inventarla.
def test_to_response_old_row_without_unit():
    record = GlucoseRecord(
        patient_id="123",
        study_id="456",
        glucose_value=110,
        unit=None,
        measured_at=datetime(2025, 3, 14, 10, 30, 0),
        id=_GID,
    )

    assert GlucoseResponseMapper().to_response(record).unit is None
