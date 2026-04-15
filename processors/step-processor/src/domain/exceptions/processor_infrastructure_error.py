"""Transient infrastructure errors (retryable by the orchestrator)."""


class StepProcessorInfrastructureError(Exception):
    """Transient infrastructure failure; the orchestrator can retry."""
