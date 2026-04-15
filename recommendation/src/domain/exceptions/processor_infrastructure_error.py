"""Errores transitorios de infraestructura (reintentables por el orquestador)."""


class RecommendationInfrastructureError(Exception):
    """Fallo transitorio de infraestructura; el orquestador puede reintentar."""
