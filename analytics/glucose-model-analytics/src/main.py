# TFM (US #7, tarea #11): arranca la Analytics que predice con el modelo de cada paciente.
import logging
import sys

import uvicorn

from app_factory import build_app


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        stream=sys.stdout,
    )
    # HTTPX escribe cada dirección que visita, y en la del fichero va el nombre del modelo.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    uvicorn.run(build_app(), host="0.0.0.0", port=6010)


if __name__ == "__main__":
    main()
