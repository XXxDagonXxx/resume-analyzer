"""
Logging configuration for the application.
Provides structured logging with appropriate formatting.
"""
import logging
import sys
from datetime import datetime


def setup_logging(debug: bool = False) -> logging.Logger:
    """
    Configure and return application logger.

    Args:
        debug: Enable debug level logging

    Returns:
        Configured logger instance
    """
    log_level = logging.DEBUG if debug else logging.INFO

    # Create logger
    logger = logging.getLogger("resume_analyzer")
    logger.setLevel(log_level)

    # Create console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(log_level)

    # Create formatter with timestamp
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)

    # Add handler to logger
    if not logger.handlers:
        logger.addHandler(handler)

    return logger
