# TFM (US #7, tarea #10): arranca el selector.
import logging
import sys
from pathlib import Path

import uvicorn
from fastapi import FastAPI

from infrastructure.carp_participants import CarpConfig, CarpParticipants, connect
from infrastructure.model_folder import open_folder
from infrastructure.model_router import create_router

FOLDER = Path("modelos")


def build_app(folder: Path, participants: CarpParticipants) -> FastAPI:
    """Abre la carpeta una sola vez: para añadir un modelo hay que reiniciar el programa."""
    app = FastAPI()
    app.include_router(create_router(open_folder(folder), participants), prefix="/api")
    return app


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        stream=sys.stdout,
    )
    app = build_app(FOLDER, CarpParticipants(connect(CarpConfig())))
    # Los demás programas escriben una línea por petición; este no, para no dejar rastro de cada pregunta.
    uvicorn.run(app, host="0.0.0.0", port=6012, access_log=False)


if __name__ == "__main__":
    main()
