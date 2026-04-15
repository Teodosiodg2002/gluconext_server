from domain.exceptions.processor_infrastructure_error import (
    StepProcessorInfrastructureError,
)


class StepStoreUnavailable(StepProcessorInfrastructureError):
    """SQLAlchemy persistence or storage operation unavailable."""
