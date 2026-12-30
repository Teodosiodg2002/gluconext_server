# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics; solo cambian los nombres.
"""Errores transitorios de infraestructura (reintentables por el orquestador)."""


class GlucoseModelAnalyticsInfrastructureError(Exception):
    """Fallo transitorio de infraestructura; el orquestador puede reintentar."""
