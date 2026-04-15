from domain.exceptions.processor_infrastructure_error import (
    GlucoseMeanAnalyticsInfrastructureError,
)


class MessagingUnavailable(GlucoseMeanAnalyticsInfrastructureError):
    """RabbitMQ / consumo o publicacion de eventos no disponible."""
