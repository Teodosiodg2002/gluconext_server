"""Errores transitorios de infraestructura (reintentables por el orquestador)."""


class GlucoseProcessorInfrastructureError(Exception):
    """Fallo transitorio de infraestructura; el orquestador puede reintentar."""
