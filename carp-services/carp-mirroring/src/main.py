import logging
import sys

from mirroring.infrastructure.scheduler.scheduler import run_mirroring

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    stream=sys.stdout,
)
logging.getLogger("pika").setLevel(logging.INFO)
logger = logging.getLogger(__name__)


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    try:
        run_mirroring()
    except KeyboardInterrupt:
        logger.info("Exiting mirroring microservice.")
    except Exception as e:
        logger.critical("Uncontrolled error: %s", e)
