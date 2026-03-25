from typing import List

from domain.model.criteria import Criteria
from domain.model.template_metric_record import TemplateMetricRecord
from domain.repository.template_metric_repository import ITemplateMetricRepository


class TemplateMetricService:
    def __init__(self, repository: ITemplateMetricRepository):
        self.repository = repository

    def get_template_metric_data(self, criteria: Criteria) -> List[TemplateMetricRecord]:
        return self.repository.fetch(criteria)

    def save_template_metric_data(self, record: TemplateMetricRecord):
        self.repository.save(record)
        return record
