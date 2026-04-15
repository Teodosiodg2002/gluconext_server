"""Errores transitorios de infraestructura (reintentables por el orquestador)."""


class GlucoseWeightLinearAnalyticsInfrastructureError(Exception):
    """Fallo transitorio de infraestructura; el orquestador puede reintentar."""
