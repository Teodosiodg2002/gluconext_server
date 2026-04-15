from mirroring.domain.exceptions.mirror_infrastructure_error import (
    MirrorInfrastructureError,
)


class MirroringStoreUnavailable(MirrorInfrastructureError):
    """Almacén de mirroring o consulta SQLAlchemy a CARP no disponible."""
