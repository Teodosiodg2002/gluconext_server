from mirroring.domain.exceptions.mirror_infrastructure_error import (
    MirrorInfrastructureError,
)


class SourcePostgresUnavailable(MirrorInfrastructureError):
    """Postgres CARP (LISTEN o lectura de secuencias) no disponible o sesión inválida."""
