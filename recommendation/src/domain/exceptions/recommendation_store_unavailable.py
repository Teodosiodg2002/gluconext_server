from domain.exceptions.processor_infrastructure_error import RecommendationInfrastructureError


class RecommendationStoreUnavailable(RecommendationInfrastructureError):
    """Persistencia SQLAlchemy u operacion de almacenamiento no disponible."""
