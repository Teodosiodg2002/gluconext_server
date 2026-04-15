from domain.exceptions.processor_infrastructure_error import (
    GlucoseWeightLinearAnalyticsInfrastructureError,
)


class MessagingUnavailable(GlucoseWeightLinearAnalyticsInfrastructureError):
    """RabbitMQ / consumo o publicacion de eventos no disponible."""
