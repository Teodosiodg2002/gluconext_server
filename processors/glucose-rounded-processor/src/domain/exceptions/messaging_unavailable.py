from domain.exceptions.processor_infrastructure_error import (
    GlucoseRoundedProcessorInfrastructureError,
)


class MessagingUnavailable(GlucoseRoundedProcessorInfrastructureError):
    """RabbitMQ event consumption/publishing unavailable."""
