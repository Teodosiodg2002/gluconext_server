from __future__ import annotations

import logging
from typing import Any

from mirroring.domain.model.data_sequence import DataSequence
from mirroring.domain.model.measurement import Measurement

logger = logging.getLogger(__name__)

class MeasurementExtractorService:
    @staticmethod
    def extract_measurements(data_sequence: DataSequence) -> list[Measurement]:
        snap = data_sequence.snapshot
        if not isinstance(snap, dict):
            return []

        out: list[Measurement] = []
        for item in snap.get("measurements", []):
            try:
                raw = item.get("data", {})
                data = raw if isinstance(raw, dict) else {}
                data_type = str(data.get("__type", "")).strip()
                dt_lower = data_type.lower()
                if dt_lower == "unknown":
                    continue
                if dt_lower == "glucose" and data.get("value") is None:
                    continue
                sensor_start_time = item.get("sensorStartTime")
                out.append(
                    Measurement(
                        data_type=data_type,
                        patient_id=data_sequence.patient_id,
                        study_id=data_sequence.study_id,
                        measured_at=sensor_start_time,
                        data=data,
                    )
                )
            except Exception as exception:
                logger.error(
                    "measurement extract sequence_id=%s: %s",
                    data_sequence.sequence_id,
                    exception,
                )
        return out
