# TFM (US #2, tarea #3): tests del validador genérico de esquemas.
import json
from importlib.resources import files
from urllib.parse import urldefrag, urljoin

import pytest

from gluconext_common.schemas import UnknownDataType, validate
from gluconext_common.schemas.validator import _registry

GLUCOSE = "com.gluconext.glucose"


def _reading(**changes):
    """Lectura de glucosa OmH mínima y válida; los argumentos sustituyen campos del cuerpo."""
    document = {
        "blood_glucose": {"value": 110, "unit": "mg/dL"},
        "effective_time_frame": {"date_time": "2026-12-10T10:00:00Z"},
    }
    document.update(changes)
    return document


def test_valid_reading_has_no_errors():
    assert validate(GLUCOSE, _reading()) == []


def test_mmol_per_litre_is_valid():
    assert validate(GLUCOSE, _reading(blood_glucose={"value": 6.1, "unit": "mmol/L"})) == []


def test_missing_unit_is_rejected():
    errors = validate(GLUCOSE, _reading(blood_glucose={"value": 110}))
    assert any("'unit' is a required property" in error for error in errors)


def test_missing_value_is_rejected():
    errors = validate(GLUCOSE, _reading(blood_glucose={"unit": "mg/dL"}))
    assert any("'value' is a required property" in error for error in errors)


def test_unit_outside_omh_enum_is_rejected():
    # El móvil envía hoy «mgdl»: el esquema solo admite «mg/dL» y «mmol/L».
    errors = validate(GLUCOSE, _reading(blood_glucose={"value": 110, "unit": "mgdl"}))
    assert any(error.startswith("blood_glucose/unit:") for error in errors)


def test_non_numeric_value_is_rejected():
    errors = validate(GLUCOSE, _reading(blood_glucose={"value": "110", "unit": "mg/dL"}))
    assert any(error.startswith("blood_glucose/value:") for error in errors)


def test_missing_time_frame_is_rejected():
    document = _reading()
    del document["effective_time_frame"]
    errors = validate(GLUCOSE, document)
    assert any("'effective_time_frame' is a required property" in error for error in errors)


def test_date_time_with_offset_is_valid():
    assert validate(GLUCOSE, _reading(effective_time_frame={"date_time": "2026-12-10T11:00:00+01:00"})) == []


def test_date_time_without_offset_is_rejected():
    errors = validate(GLUCOSE, _reading(effective_time_frame={"date_time": "2026-12-10T10:00:00"}))
    assert errors != []


@pytest.mark.parametrize("value", ["ayer", "2026-12-10", "2026-13-40T10:00:00Z"])
def test_malformed_date_time_is_rejected(value):
    assert validate(GLUCOSE, _reading(effective_time_frame={"date_time": value})) != []


def test_time_interval_is_valid():
    interval = {"time_interval": {"start_date_time": "2026-12-10T10:00:00Z", "end_date_time": "2026-12-10T10:05:00Z"}}
    assert validate(GLUCOSE, _reading(effective_time_frame=interval)) == []


def test_optional_fields_resolve_offline():
    document = _reading(
        specimen_source="interstitial fluid",
        temporal_relationship_to_meal="fasting",
        temporal_relationship_to_sleep="on waking",
        descriptive_statistic="average",
    )
    assert validate(GLUCOSE, document) == []


def test_invalid_optional_field_is_rejected():
    errors = validate(GLUCOSE, _reading(specimen_source="blood"))
    assert any(error.startswith("specimen_source:") for error in errors)


def test_unknown_data_type_raises():
    with pytest.raises(UnknownDataType):
        validate("com.gluconext.insulin", _reading())


def test_every_reference_resolves_locally():
    # Sin red: cada $ref de los esquemas copiados debe estar en el registro local.
    schemas = files("gluconext_common.schemas")
    index = json.loads((schemas / "index.json").read_text(encoding="utf-8"))
    registry = _registry()
    unresolved = []
    for folder, prefix in index["folders"].items():
        for schema_file in (schemas / folder).iterdir():
            contents = json.loads(schema_file.read_text(encoding="utf-8"))
            base = contents.get("$id", prefix + schema_file.name)
            for ref in _refs(contents):
                if ref.startswith("#"):
                    continue
                target = urldefrag(urljoin(base, ref))[0]
                if target not in registry:
                    unresolved.append(f"{folder}/{schema_file.name} -> {target}")
    assert unresolved == []


def test_every_declared_data_type_has_a_local_schema():
    index = json.loads((files("gluconext_common.schemas") / "index.json").read_text(encoding="utf-8"))
    registry = _registry()
    assert all(uri in registry for uri in index["data_types"].values())


def _refs(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "$ref" and isinstance(value, str):
                yield value
            else:
                yield from _refs(value)
    elif isinstance(node, list):
        for value in node:
            yield from _refs(value)
