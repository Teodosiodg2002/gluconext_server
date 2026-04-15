from domain.exceptions.processor_infrastructure_error import (
    GlucoseProcessorInfrastructureError,
)


class GlucoseStoreUnavailable(GlucoseProcessorInfrastructureError):
    """SQLAlchemy persistence or storage operation is unavailable."""
