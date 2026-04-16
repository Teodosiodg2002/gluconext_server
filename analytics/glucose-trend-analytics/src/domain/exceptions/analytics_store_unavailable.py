from domain.exceptions.processor_infrastructure_error import (
    GlucoseTrendAnalyticsInfrastructureError,
)


class AnalyticsStoreUnavailable(GlucoseTrendAnalyticsInfrastructureError):
    """Persistencia SQLAlchemy u operacion de almacenamiento no disponible."""
