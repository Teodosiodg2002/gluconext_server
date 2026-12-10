# TFM (US #2, tarea #4): traduce un mensaje de glucosa de CARP al cuerpo de omh:blood-glucose-4.0,
# que después se valida con gluconext_common.schemas.validate.
from datetime import datetime, timedelta, timezone

from application.dto.glucose_message_dto import GlucoseMessageDto

# TFM: tipo de dato declarado en gluconext_common/schemas/index.json.
GLUCOSE_DATA_TYPE = "com.gluconext.glucose"

# TFM: unidad de entrada -> unidad de omh:blood-glucose. El móvil envía «mgdl» (gluconext_mobile, glucose.dart);
# las dos unidades OmH se aceptan tal cual. Cualquier otra se rechaza: no se adivina.
_OMH_UNITS = {"mgdl": "mg/dL", "mg/dL": "mg/dL", "mmol/L": "mmol/L"}

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


class UnsupportedGlucoseUnit(ValueError):
    """La unidad no tiene traducción conocida a las de omh:blood-glucose."""


def to_omh_unit(unit) -> str:
    if not isinstance(unit, str) or unit not in _OMH_UNITS:
        raise UnsupportedGlucoseUnit(f"unidad de glucosa no admitida: {unit!r}")
    return _OMH_UNITS[unit]


def to_rfc3339_utc(epoch_microseconds: int) -> str:
    """sensorStartTime (microsegundos desde 1970 en UTC) -> fecha y hora RFC 3339 en UTC, acabada en «Z»."""
    try:
        moment = _EPOCH + timedelta(microseconds=epoch_microseconds)
    except OverflowError as exception:
        # TFM (US #2, tarea #5): fuera del rango de fechas (años 1-9999) es un dato inválido, no un fallo
        # inesperado; como ValueError, el consumidor lo descarta sin reencolar.
        raise ValueError(f"measured_at fuera de rango: {epoch_microseconds}") from exception
    return moment.isoformat().replace("+00:00", "Z")


class OmhGlucoseMapper:
    def to_omh_body(self, message: GlucoseMessageDto) -> dict:
        return {
            "blood_glucose": {
                "value": message.payload.get("value"),
                "unit": to_omh_unit(message.payload.get("unit")),
            },
            "effective_time_frame": {"date_time": to_rfc3339_utc(message.measured_at)},
        }
