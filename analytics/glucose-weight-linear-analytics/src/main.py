import logging
import sys

import uvicorn

from app_factory import build_app

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    stream=sys.stdout,
)
logging.getLogger("pika").setLevel(logging.INFO)
logger = logging.getLogger(__name__)

app = build_app()

if __name__ == "__main__":
    try:
        uvicorn.run("main:app", host="0.0.0.0", port=6010, reload=False)
    except KeyboardInterrupt:
        logger.info("Exiting glucose weight linear analytics.")
