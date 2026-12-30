# TFM (US #7, tarea #10): las dos preguntas que contesta el selector.
import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from domain.model_selection import Model, select_model
from infrastructure.carp_participants import CarpParticipants, CarpUnavailable

logger = logging.getLogger(__name__)


class ModelQuery(BaseModel):
    patientId: str


def create_router(models: list[Model], participants: CarpParticipants) -> APIRouter:
    router = APIRouter()
    files = {model.name: model.file for model in models}

    @router.post("/model-queries")
    def get_model(query: ModelQuery):
        """Qué modelo le toca a un paciente y cómo se usa. No escribe nada, salvo que CARP no conteste."""
        try:
            sex = participants.find_sex(query.patientId)
        except CarpUnavailable as error:
            # Elegir aquí el general sería dar por bueno un fallo: quien pregunta puede volver a intentarlo.
            logger.warning("CARP no contesta (%s): una pregunta se queda sin modelo", error)
            raise HTTPException(503, "CARP no contesta") from None
        model = select_model(models, sex)
        return {"model": {"name": model.name, "instructions": model.instructions} if model else None}

    @router.get("/models/{name}/file")
    def get_file(name: str):
        """El fichero de un modelo admitido."""
        if name not in files:
            raise HTTPException(404, "No hay ningún modelo con ese nombre")
        return FileResponse(files[name], media_type="application/octet-stream")

    return router
