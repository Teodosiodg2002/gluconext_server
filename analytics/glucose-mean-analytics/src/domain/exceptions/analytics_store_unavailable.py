from domain.exceptions.processor_infrastructure_error import (
    GlucoseMeanAnalyticsInfrastructureError,
)


class AnalyticsStoreUnavailable(GlucoseMeanAnalyticsInfrastructureError):
    """Persistencia SQLAlchemy u operacion de almacenamiento no disponible."""
