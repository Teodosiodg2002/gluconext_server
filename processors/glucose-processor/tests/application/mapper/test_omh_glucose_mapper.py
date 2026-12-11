# TFM (US #2, tarea #5): tests del mapper de CARP a omh:blood-glucose-4.0.
from datetime import datetime, timezone

import pytest

from gluconext_common.schemas import validate
from application.dto.glucose_message_dto import GlucoseMessageDto
from application.mapper.omh_glucose_mapper import (
    GLUCOSE_DATA_TYPE,
    OmhGlucoseMapper,
    UnsupportedGlucoseUnit,
    to_omh_unit,
    to_rfc3339_utc,
)

_MEASURED_AT_US = int(datetime(2026, 3, 14, 10, 0, 0, tzinfo=timezone.utc).timestamp()) * 1_000_000


def _message(payload: dict) -> GlucoseMessageDto:
    return GlucoseMessageDto(
        data_type="glucose",
        patient_id="123",
        study_id="456",
        measured_at=_MEASURED_AT_US,
        source_id=1,
        event_id="evt-1",
        payload=payload,
    )


@pytest.mark.parametrize(
    ("unit", "expected"),
    [("mgdl", "mg/dL"), ("mg/dL", "mg/dL"), ("mmol/L", "mmol/L")],
)
def test_to_omh_unit_translates_known_units(unit, expected):
    assert to_omh_unit(unit) == expected


@pytest.mark.parametrize("unit", ["mg/dl", "MGDL", "mmol/l", "", None, 120, ["mgdl"]])
def test_to_omh_unit_rejects_unknown_units(unit):
    with pytest.raises(UnsupportedGlucoseUnit):
        to_omh_unit(unit)


def test_to_rfc3339_utc_ends_in_z():
    assert to_rfc3339_utc(_MEASURED_AT_US) == "2026-03-14T10:00:00Z"


def test_to_rfc3339_utc_keeps_microseconds():
    assert to_rfc3339_utc(_MEASURED_AT_US + 123456) == "2026-03-14T10:00:00.123456Z"


@pytest.mark.parametrize("epoch_microseconds", [10**20, -(10**20)])
def test_to_rfc3339_utc_out_of_range_raises_value_error(epoch_microseconds):
    with pytest.raises(ValueError):
        to_rfc3339_utc(epoch_microseconds)


def test_to_omh_body_builds_blood_glucose():
    body = OmhGlucoseMapper().to_omh_body(_message({"value": 120.5, "unit": "mgdl"}))

    assert body == {
        "blood_glucose": {"value": 120.5, "unit": "mg/dL"},
        "effective_time_frame": {"date_time": "2026-03-14T10:00:00Z"},
    }


def test_to_omh_body_is_valid_against_the_official_schema():
    body = OmhGlucoseMapper().to_omh_body(_message({"value": 6.1, "unit": "mmol/L"}))

    assert validate(GLUCOSE_DATA_TYPE, body) == []


def test_to_omh_body_rejects_unknown_unit():
    with pytest.raises(UnsupportedGlucoseUnit):
        OmhGlucoseMapper().to_omh_body(_message({"value": 120, "unit": "mg/dl"}))
