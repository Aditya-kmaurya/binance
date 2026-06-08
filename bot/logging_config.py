import logging
import os
from logging.handlers import RotatingFileHandler


def setup_logging() -> logging.Logger:
    """Sets up the rotating file logging for the trading bot."""
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "app.log")

    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.INFO)

    # Prevent adding handlers multiple times if config is loaded multiple times
    if not logger.handlers:
        # Match example timestamp style: YYYY-MM-DD HH:MM:SS
        formatter = logging.Formatter(
            fmt="%(asctime)s %(levelname)s %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # Rotating file handler (5 MB, max 3 backups)
        file_handler = RotatingFileHandler(
            log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


# Instantiate logger
logger = setup_logging()
