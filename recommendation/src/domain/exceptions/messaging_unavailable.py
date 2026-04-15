from domain.exceptions.processor_infrastructure_error import RecommendationInfrastructureError


class MessagingUnavailable(RecommendationInfrastructureError):
    """RabbitMQ event consumption is unavailable."""
