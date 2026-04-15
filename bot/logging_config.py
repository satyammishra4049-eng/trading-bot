"""
Logging configuration for the trading bot.

Sets up dual logging:
  - Console: INFO level with concise formatting
  - File: DEBUG level with detailed formatting (trading_bot.log)
"""

import logging
import os


def setup_logging() -> logging.Logger:
    """
    Configure and return the application logger.

    Returns:
        Configured logger instance.
    """
    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.DEBUG)

    # Avoid adding duplicate handlers on repeated calls
    if logger.handlers:
        return logger

    # --- File handler (DEBUG level - captures everything) ---
    log_file = "trading_bot.log"

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s.%(funcName)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_fmt)

    # --- Console handler (INFO level - user-facing messages only) ---
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_fmt = logging.Formatter("%(levelname)-8s | %(message)s")
    console_handler.setFormatter(console_fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.info("Logging initialised  →  %s", log_file)
    return logger
