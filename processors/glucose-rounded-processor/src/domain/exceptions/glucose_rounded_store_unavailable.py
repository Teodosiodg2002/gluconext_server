from domain.exceptions.processor_infrastructure_error import (
    GlucoseRoundedProcessorInfrastructureError,
)


class GlucoseRoundedStoreUnavailable(GlucoseRoundedProcessorInfrastructureError):
    """SQLAlchemy persistence or storage operation unavailable."""
