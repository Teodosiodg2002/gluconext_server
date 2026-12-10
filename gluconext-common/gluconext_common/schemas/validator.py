# TFM (US #2, tarea #3): validación genérica de datos contra esquemas declarativos.
# Añadir un tipo de dato nuevo = copiar su esquema en schemas/<carpeta>/ y añadir una línea en index.json;
# no hace falta programar nada por tipo. Todos los $ref se resuelven en local: validar no usa la red.
import json
from datetime import datetime
from functools import lru_cache
from importlib.resources import files

from jsonschema import FormatChecker
from jsonschema.validators import validator_for
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

_SCHEMAS = files("gluconext_common.schemas")


class UnknownDataType(KeyError):
    """El tipo de dato no tiene esquema declarado en index.json."""


def _load_json(resource):
    return json.loads(resource.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _index():
    return _load_json(_SCHEMAS / "index.json")


@lru_cache(maxsize=1)
def _registry():
    resources = []
    for folder, prefix in _index()["folders"].items():
        for schema_file in sorted((_SCHEMAS / folder).iterdir(), key=lambda f: f.name):
            if not schema_file.name.endswith(".json"):
                continue
            contents = _load_json(schema_file)
            resource = Resource.from_contents(contents, default_specification=DRAFT7)
            # TFM: cada esquema se registra con la URI de su ruta, que es la que usan los $ref,
            # y también con su $id: los $id de IEEE no llevan versión y alguno oficial trae erratas.
            resources.append((prefix + schema_file.name, resource))
            if "$id" in contents:
                resources.append((contents["$id"], resource))
    return Registry().with_resources(resources)


# TFM: draft-07 no comprueba «format» por defecto. Solo se activa «date-time», con la regla
# de RFC 3339 §5.6 que cita date-time-1.0 de IEEE 1752: fecha, «T», hora y zona horaria obligatoria.
_FORMAT_CHECKER = FormatChecker(formats=())


@_FORMAT_CHECKER.checks("date-time", raises=ValueError)
def _is_date_time_with_offset(value):
    if not isinstance(value, str):
        return True
    if "T" not in value.upper():
        return False
    return datetime.fromisoformat(value).tzinfo is not None


@lru_cache(maxsize=None)
def _validator(data_type):
    data_types = _index()["data_types"]
    if data_type not in data_types:
        raise UnknownDataType(data_type)
    schema = _registry()[data_types[data_type]].contents
    validator_class = validator_for(schema)
    return validator_class(schema, registry=_registry(), format_checker=_FORMAT_CHECKER)


def validate(data_type: str, document: dict) -> list[str]:
    """Valida el documento contra el esquema de su tipo. Devuelve los errores (lista vacía si es válido)."""
    errors = _validator(data_type).iter_errors(document)
    return sorted(
        f"{'/'.join(str(part) for part in error.absolute_path) or '(raíz)'}: {error.message}"
        for error in errors
    )
