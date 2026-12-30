# TFM (US #7, tarea #11): copia de glucose-weight-linear-analytics, con un error más: el del selector.
from domain.exceptions.analytics_store_unavailable import AnalyticsStoreUnavailable
from domain.exceptions.messaging_unavailable import MessagingUnavailable
from domain.exceptions.model_selector_unavailable import ModelSelectorUnavailable
from domain.exceptions.processor_infrastructure_error import (
    GlucoseModelAnalyticsInfrastructureError,
)

__all__ = [
    "GlucoseModelAnalyticsInfrastructureError",
    "AnalyticsStoreUnavailable",
    "MessagingUnavailable",
    "ModelSelectorUnavailable",
]
