# ============================================================
# Logging - Centralized logging configuration
# ============================================================

import os
import sys
import logging
from typing import Optional
from logging.handlers import RotatingFileHandler


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    log_format: Optional[str] = None,
    max_bytes: int = 10 * 1024 * 1024,  # 10 MB
    backup_count: int = 5,
) -> logging.Logger:
    """
    Configure centralized logging for the agent system.

    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        log_file: Path to log file. If None, logs to console only.
        log_format: Custom log format string.
        max_bytes: Max log file size before rotation.
        backup_count: Number of backup log files to keep.

    Returns:
        Configured root logger.
    """
    if log_format is None:
        log_format = "%(asctime)s | %(name)-20s | %(levelname)-8s | %(message)s"

    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Clear existing handlers
    root_logger.handlers.clear()

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(logging.Formatter(log_format))
    root_logger.addHandler(console_handler)

    # File handler (if specified)
    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        file_handler = RotatingFileHandler(
            log_file, maxBytes=max_bytes, backupCount=backup_count
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(logging.Formatter(log_format))
        root_logger.addHandler(file_handler)

    return root_logger


def get_agent_logger(agent_name: str) -> logging.Logger:
    """
    Get a logger configured for a specific agent.

    Args:
        agent_name: Name of the agent.

    Returns:
        Logger instance.
    """
    return logging.getLogger(f"agent.{agent_name}")


class AgentLogAdapter(logging.LoggerAdapter):
    """
    Custom log adapter that adds agent context to log messages.
    """

    def process(self, msg, kwargs):
        return f"[{self.extra.get('agent_name', 'unknown')}] {msg}", kwargs
