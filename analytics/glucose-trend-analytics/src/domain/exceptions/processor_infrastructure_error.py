"""Errores transitorios de infraestructura (reintentables por el orquestador)."""


class GlucoseTrendAnalyticsInfrastructureError(Exception):
    """Fallo transitorio de infraestructura; el orquestador puede reintentar."""
