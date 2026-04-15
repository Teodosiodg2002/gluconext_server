from domain.exceptions.processor_infrastructure_error import (
    StepProcessorInfrastructureError,
)


class MessagingUnavailable(StepProcessorInfrastructureError):
    """RabbitMQ event consumption/publishing unavailable."""
