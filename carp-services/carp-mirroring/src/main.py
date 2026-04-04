import logging
import sys

from mirroring.worker import run_mirroring

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    try:
        run_mirroring()
    except KeyboardInterrupt:
        logger.info("Exiting mirroring microservice.")
    except Exception as e:
        logger.critical("Uncontrolled error: %s", e)
