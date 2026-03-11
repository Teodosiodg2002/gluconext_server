from abc import ABC, abstractmethod

from domain.model.recommendation_record import RecommendationRecord


class IRecommendationRepository(ABC):
    @abstractmethod
    def save(self, record: RecommendationRecord) -> RecommendationRecord | None:
        pass
