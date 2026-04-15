from domain.exceptions.processor_infrastructure_error import (
    GlucoseProcessorInfrastructureError,
)


class MessagingUnavailable(GlucoseProcessorInfrastructureError):
    """RabbitMQ event consumption/publishing is unavailable."""
