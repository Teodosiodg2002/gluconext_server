# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics; solo cambian los nombres.
from domain.exceptions.processor_infrastructure_error import (
    GlucoseModelAnalyticsInfrastructureError,
)


class MessagingUnavailable(GlucoseModelAnalyticsInfrastructureError):
    """RabbitMQ / consumo o publicacion de eventos no disponible."""
