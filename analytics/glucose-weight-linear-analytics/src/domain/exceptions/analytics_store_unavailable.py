from domain.exceptions.processor_infrastructure_error import (
    GlucoseWeightLinearAnalyticsInfrastructureError,
)


class AnalyticsStoreUnavailable(GlucoseWeightLinearAnalyticsInfrastructureError):
    """Persistencia SQLAlchemy u operacion de almacenamiento no disponible."""
