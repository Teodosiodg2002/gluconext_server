from mirroring.domain.exceptions.mirror_infrastructure_error import (
    MirrorInfrastructureError,
)


class MessagingUnavailable(MirrorInfrastructureError):
    """RabbitMQ / publicación de eventos no disponible."""
