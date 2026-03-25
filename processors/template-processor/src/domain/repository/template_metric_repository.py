from abc import ABC, abstractmethod
from typing import List

from domain.model.criteria import Criteria
from domain.model.template_metric_record import TemplateMetricRecord


class ITemplateMetricRepository(ABC):
    @abstractmethod
    def fetch(self, criteria: Criteria) -> List[TemplateMetricRecord]:
        pass  # pragma: no cover

    @abstractmethod
    def save(self, record: TemplateMetricRecord):
        pass  # pragma: no cover
