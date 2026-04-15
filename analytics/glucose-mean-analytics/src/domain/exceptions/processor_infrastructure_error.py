"""Errores transitorios de infraestructura (reintentables por el orquestador)."""


class GlucoseMeanAnalyticsInfrastructureError(Exception):
    """Fallo transitorio de infraestructura; el orquestador puede reintentar."""
