# Prerequisites & Setup
# pip install requests
import logging
from logging.handlers import RotatingFileHandler
import sys


def setup_logger(log_file: str = "app_debug.log") -> logging.Logger:
    """Configures a logger that outputs to both a rotating file and stdout."""
    logger = logging.getLogger("ProjectApp")
    logger.setLevel(logging.DEBUG)

    # Prevent duplicate handlers if setup_logger is called multiple times
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(filename)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # 1. File Handler (rotates at 1MB, keeps 3 backups)
    file_handler = RotatingFileHandler(
        log_file, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # 2. Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger


def simulate_application_workflow(logger: logging.Logger):
    logger.info("Application startup initiated.")
    logger.debug("Loading user session parameters: {'user_id': 402, 'role': 'admin'}")

    items = [100, 250, 0]
    for divisor in items:
        try:
            logger.debug(f"Attempting division with divisor={divisor}")
            result = 1000 / divisor
            logger.info(f"Calculation succeeded: 1000 / {divisor} = {result}")
        except ZeroDivisionError:
            # logger.exception automatically captures the full stack trace
            logger.exception("Critical math error encountered during batch processing!")

    logger.info("Application workflow completed.")


if __name__ == "__main__":
    app_logger = setup_logger("app_debug.log")
    simulate_application_workflow(app_logger)
    print("\nCheck 'app_debug.log' for full debug and traceback records.")
