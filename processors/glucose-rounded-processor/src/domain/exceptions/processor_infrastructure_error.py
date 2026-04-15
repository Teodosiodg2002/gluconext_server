"""Transient infrastructure errors (retryable by the orchestrator)."""


class GlucoseRoundedProcessorInfrastructureError(Exception):
    """Transient infrastructure failure; the orchestrator can retry."""
