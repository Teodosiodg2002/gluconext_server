from abc import ABC, abstractmethod

from domain.model.criteria import Criteria
from domain.model.recommendation_record import RecommendationRecord


class IRecommendationRepository(ABC):
    @abstractmethod
    def save(self, record: RecommendationRecord) -> RecommendationRecord | None:
        pass  # pragma: no cover

    @abstractmethod
    def save_batch(self, records: list[RecommendationRecord]) -> list[RecommendationRecord]:
        pass  # pragma: no cover

    @abstractmethod
    def find_latest(self, criteria: Criteria) -> RecommendationRecord | None:
        pass  # pragma: no cover

    @abstractmethod
    def fetch(self, criteria: Criteria) -> list[RecommendationRecord]:
        pass  # pragma: no cover
