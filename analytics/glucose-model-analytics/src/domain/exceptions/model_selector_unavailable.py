# TFM (US #7, tarea #11): el selector no contesta. No es lo mismo que contestar que no hay modelo.
from domain.exceptions.processor_infrastructure_error import GlucoseModelAnalyticsInfrastructureError


class ModelSelectorUnavailable(GlucoseModelAnalyticsInfrastructureError):
    """No se sabe qué modelo le toca al paciente. El mensaje dice qué ha fallado, no de quién se preguntaba."""
