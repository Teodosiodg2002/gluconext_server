from domain.exceptions.processor_infrastructure_error import (
    GlucoseTrendAnalyticsInfrastructureError,
)


class MessagingUnavailable(GlucoseTrendAnalyticsInfrastructureError):
    """RabbitMQ / consumo o publicacion de eventos no disponible."""
