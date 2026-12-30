# TFM (US #7, tarea #11): pregunta al selector qué modelo le toca a cada paciente y lo abre.
# Solo le dice qué paciente es. El sexo lo busca el selector, y aquí no llega.
import logging
from urllib.parse import quote

import httpx

from application.service.glucose_model import GlucoseModel, UnusableModel
from domain.exceptions import ModelSelectorUnavailable
from domain.repository.model_selector import IModelSelector
from infrastructure.adapter.out.config.model_selector_config import ModelSelectorConfig

logger = logging.getLogger(__name__)


class ModelSelectorHttp(IModelSelector):
    def __init__(self, client: httpx.Client | None = None) -> None:
        self._client = client or _connect(ModelSelectorConfig())
        # Abrir un modelo es lento: se hace una vez y se guarda aquí, con las instrucciones con las que se abrió.
        self._opened: dict[str, tuple[dict, GlucoseModel | None]] = {}

    def find_model(self, patient_id: str) -> tuple[str, GlucoseModel] | None:
        try:
            chosen = self._ask("POST", "/api/model-queries", json={"patientId": patient_id}).json()["model"]
            if chosen is None:
                return None
            name, instructions = chosen["name"], chosen["instructions"]
            # Si cambian las instrucciones es que han cambiado el modelo o su ficha: se abre otra vez.
            if name not in self._opened or self._opened[name][0] != instructions:
                file = self._ask("GET", f"/api/models/{quote(name, safe='')}/file").content
                self._opened[name] = (instructions, _open(name, file, instructions))
        except httpx.HTTPStatusError as error:
            raise ModelSelectorUnavailable(f"contesta {error.response.status_code}") from None
        except httpx.RequestError as error:
            raise ModelSelectorUnavailable(type(error).__name__) from None
        model = self._opened[name][1]
        return (name, model) if model else None

    def _ask(self, method, path, **data):
        return self._client.request(method, path, **data).raise_for_status()

    def close(self) -> None:
        self._client.close()


def _connect(config):
    return httpx.Client(base_url=config.base_url, timeout=config.model_selector_timeout_seconds)


def _open(name, file, instructions):
    """El modelo abierto, o None si no se puede usar. El aviso sale una vez, no con cada lectura."""
    try:
        return GlucoseModel(file, instructions)
    except UnusableModel as reason:
        logger.warning("%s no se puede usar: %s. No habrá predicciones con él", name, reason)
        return None
