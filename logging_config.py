import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logging():
    # Create the logs folder if it does not already exist.
    os.makedirs("logs", exist_ok=True)

    logger = logging.getLogger("support_ticket_app")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    # Avoid adding duplicate handlers during development reloads.
    if logger.handlers:
        return logger

    # Store logs in a file, rotating when it reaches 2 MB.
    file_handler = RotatingFileHandler(
        "logs/application.log",
        maxBytes=2 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8"
    )

    # Also display logs in the terminal.
    console_handler = logging.StreamHandler()

    log_format = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    file_handler.setFormatter(log_format)
    console_handler.setFormatter(log_format)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger

logger = setup_logging()
