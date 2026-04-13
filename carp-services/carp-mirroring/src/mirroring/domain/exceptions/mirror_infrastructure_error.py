"""Errores transitorios de infraestructura (reintentables por el orquestador)."""


class MirrorInfrastructureError(Exception):
    """Fallo transitorio de infraestructura; el orquestador puede reintentar."""
