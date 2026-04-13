"""Errores de dominio para fallos de infraestructura conocidos (reintentables)."""


class MirrorInfrastructureError(Exception):
    """Fallo transitorio de infraestructura; el orquestador puede reintentar."""


class SourcePostgresUnavailable(MirrorInfrastructureError):
    """Postgres CARP (LISTEN o lectura de secuencias) no disponible o sesión inválida."""


class MirroringStoreUnavailable(MirrorInfrastructureError):
    """Almacén de mirroring o consulta SQLAlchemy a CARP no disponible."""


class MessagingUnavailable(MirrorInfrastructureError):
    """RabbitMQ / publicación de eventos no disponible."""
