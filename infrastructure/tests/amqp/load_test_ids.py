"""IDs fijos para pruebas de carga (columnas UUID en TimescaleDB)."""
from __future__ import annotations

import uuid

LOAD_TEST_NAMESPACE = uuid.UUID("11111111-1111-4111-8111-000000000000")

DEFAULT_LOAD_PATIENT_ID = str(uuid.uuid5(LOAD_TEST_NAMESPACE, "load-patient-0"))
DEFAULT_LOAD_STUDY_ID = "22222222-2222-4222-8222-222222222222"


def load_patient_id(index: int) -> str:
    return str(uuid.uuid5(LOAD_TEST_NAMESPACE, f"load-patient-{index}"))
