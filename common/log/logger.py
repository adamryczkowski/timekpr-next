"""
Modern logging module for timekpr-next using Python's standard logging.

This module provides a unified logging interface that supports:
- Console output for development
- Systemd journal integration when available
- File-based logging as fallback

Usage:
    from timekpr.common.log.logger import get_logger, setup_logging

    # Setup logging once at application startup
    setup_logging(name="timekpr", level=LogLevel.INFO)

    # Get a logger instance
    logger = get_logger(__name__)
    logger.info("Application started")

Created as part of Milestone 2: Logging Modernization.
"""

from __future__ import annotations

import logging
import os
import sys
import warnings
from enum import IntEnum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from logging import Handler

# Import constants - try relative import first (for tests), fall back to package import
# This order is important because tests mock the timekpr package
try:
    from common.constants import constants as cons
except ImportError:
    from timekpr.common.constants import constants as cons  # type: ignore[no-redef]

__all__ = [
    "LogLevel",
    "LogOwner",
    "get_logger",
    "setup_logging",
    "get_log_level",
    "set_log_level",
    "is_debug_enabled",
    "flush_handlers",
]


class LogLevel(IntEnum):
    """Log levels matching the legacy timekpr constants.

    These map to Python's standard logging levels:
    - NONE (0) -> logging.CRITICAL + 10 (effectively disabled)
    - INFO (1) -> logging.INFO
    - DEBUG (2) -> logging.DEBUG
    - EXTRA_DEBUG (3) -> logging.DEBUG - 5 (more verbose than DEBUG)
    """

    NONE = cons.TK_LOG_LEVEL_NONE
    INFO = cons.TK_LOG_LEVEL_INFO
    DEBUG = cons.TK_LOG_LEVEL_DEBUG
    EXTRA_DEBUG = cons.TK_LOG_LEVEL_EXTRA_DEBUG

    def to_logging_level(self) -> int:
        """Convert timekpr log level to Python logging level."""
        mapping = {
            LogLevel.NONE: logging.CRITICAL + 10,  # Effectively disabled
            LogLevel.INFO: logging.INFO,
            LogLevel.DEBUG: logging.DEBUG,
            LogLevel.EXTRA_DEBUG: logging.DEBUG - 5,  # More verbose than DEBUG
        }
        return mapping.get(self, logging.INFO)

    @classmethod
    def from_int(cls, value: int) -> LogLevel:
        """Create LogLevel from integer value."""
        try:
            return cls(value)
        except ValueError:
            return cls.INFO


class LogOwner(IntEnum):
    """Log owner types matching the legacy timekpr constants."""

    SERVER = cons.TK_LOG_OWNER_SRV
    CLIENT = cons.TK_LOG_OWNER_CLIENT
    ADMIN = cons.TK_LOG_OWNER_ADMIN
    ADMIN_SU = cons.TK_LOG_OWNER_ADMIN_SU


# Custom logging level for EXTRA_DEBUG
EXTRA_DEBUG_LEVEL = logging.DEBUG - 5
logging.addLevelName(EXTRA_DEBUG_LEVEL, "EXTRA_DEBUG")


def _get_log_filename(owner: LogOwner, username: str) -> str:
    """Get the log file name based on the log owner type.

    Args:
        owner: The log owner type.
        username: The username to include in the log file name.

    Returns:
        The log file name with the username substituted.
    """
    log_files = {
        LogOwner.CLIENT: cons.TK_LOG_FILE_CLIENT,
        LogOwner.ADMIN: cons.TK_LOG_FILE_ADMIN,
        LogOwner.ADMIN_SU: cons.TK_LOG_FILE_ADMIN_SU,
        LogOwner.SERVER: cons.TK_LOG_FILE,
    }
    log_file = log_files.get(owner, cons.TK_LOG_FILE)
    return log_file.replace(cons.TK_LOG_USER, username, 1)


def _create_journal_handler() -> Handler | None:
    """Create a systemd journal handler if available.

    Returns:
        JournalHandler if systemd.journal is available, None otherwise.
    """
    try:
        from systemd.journal import JournalHandler

        handler = JournalHandler(SYSLOG_IDENTIFIER="timekpr")
        # JournalHandler doesn't need a formatter - journald handles formatting
        return handler
    except ImportError:
        return None


def _create_console_handler(level: int) -> Handler:
    """Create a console handler for development/TTY output.

    Args:
        level: The logging level for the handler.

    Returns:
        A configured StreamHandler.
    """
    handler = logging.StreamHandler(sys.stderr)
    handler.setLevel(level)

    # Use a detailed format for console output
    formatter = logging.Formatter(
        fmt="%(asctime)s.%(msecs)03d: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    return handler


def _create_file_handler(log_dir: str, owner: LogOwner, username: str, level: int) -> Handler | None:
    """Create a file handler for logging to a file.

    Args:
        log_dir: Directory where log files will be stored.
        owner: The log owner type.
        username: The username for the log file.
        level: The logging level for the handler.

    Returns:
        A configured FileHandler, or None if the file cannot be created.
    """
    log_filename = _get_log_filename(owner, username)
    log_path = os.path.join(log_dir, log_filename)

    try:
        handler = logging.FileHandler(log_path, mode="a", encoding="utf-8")
        handler.setLevel(level)

        formatter = logging.Formatter(
            fmt="%(asctime)s.%(msecs)03d: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        return handler
    except OSError as e:
        warnings.warn(f"Could not create log file {log_path}: {e}", stacklevel=2)
        return None


# Module-level state
_root_logger: logging.Logger | None = None
_current_level: LogLevel = LogLevel.INFO
_is_initialized: bool = False


def setup_logging(
    name: str = "timekpr",
    level: LogLevel | int = LogLevel.INFO,
    log_dir: str | None = None,
    owner: LogOwner | int = LogOwner.SERVER,
    username: str = "",
    use_journal: bool = True,
    use_console: bool | None = None,
    use_file: bool = True,
) -> logging.Logger:
    """Set up logging configuration for the application.

    This function configures the root timekpr logger with appropriate handlers
    based on the environment:
    - Systemd journal handler when running under systemd (if available)
    - Console handler when running in a TTY (development mode)
    - File handler for persistent logging

    Args:
        name: The name for the root logger (default: "timekpr").
        level: The log level (LogLevel enum or legacy integer constant).
        log_dir: Directory for log files. If None, file logging is disabled.
        owner: The log owner type (server, client, admin, etc.).
        username: Username for log file naming.
        use_journal: Whether to use systemd journal if available.
        use_console: Whether to use console output. If None, auto-detect based on TTY.
        use_file: Whether to use file logging.

    Returns:
        The configured root logger.
    """
    global _root_logger, _current_level, _is_initialized

    # Convert integer level to LogLevel if needed
    if isinstance(level, int) and not isinstance(level, LogLevel):
        level = LogLevel.from_int(level)

    # Convert integer owner to LogOwner if needed
    if isinstance(owner, int) and not isinstance(owner, LogOwner):
        try:
            owner = LogOwner(owner)
        except ValueError:
            owner = LogOwner.SERVER

    _current_level = level
    python_level = level.to_logging_level()

    # Get or create the root logger
    logger = logging.getLogger(name)
    logger.setLevel(python_level)

    # Clear any existing handlers to avoid duplicates
    logger.handlers.clear()

    # Prevent propagation to the root logger
    logger.propagate = False

    # Determine if we should use console output
    if use_console is None:
        # Auto-detect: use console if running in a TTY or in development mode
        use_console = sys.stderr.isatty() or cons.TK_DEV_ACTIVE

    # Add handlers based on configuration
    handlers_added = 0

    # Try to add systemd journal handler first (preferred for systemd services)
    if use_journal:
        journal_handler = _create_journal_handler()
        if journal_handler is not None:
            journal_handler.setLevel(python_level)
            logger.addHandler(journal_handler)
            handlers_added += 1

    # Add console handler for development/TTY
    if use_console:
        console_handler = _create_console_handler(python_level)
        logger.addHandler(console_handler)
        handlers_added += 1

    # Add file handler if log directory is specified
    if use_file and log_dir is not None:
        file_handler = _create_file_handler(log_dir, owner, username, python_level)
        if file_handler is not None:
            logger.addHandler(file_handler)
            handlers_added += 1

    # If no handlers were added, add a NullHandler to prevent "no handler" warnings
    if handlers_added == 0:
        logger.addHandler(logging.NullHandler())

    _root_logger = logger
    _is_initialized = True

    return logger


def get_logger(name: str | None = None) -> logging.Logger:
    """Get a logger instance.

    If setup_logging() has not been called, this will return a logger
    with a NullHandler to prevent "no handler" warnings.

    Args:
        name: The name for the logger. If None, returns the root timekpr logger.
              If a module name is provided (e.g., __name__), it will be used
              as a child of the timekpr logger.

    Returns:
        A configured Logger instance.
    """
    global _root_logger

    if _root_logger is None:
        # Create a minimal logger if setup hasn't been called
        _root_logger = logging.getLogger("timekpr")
        _root_logger.addHandler(logging.NullHandler())

    if name is None:
        return _root_logger

    # If the name starts with "timekpr.", use it directly
    # Otherwise, create it as a child of the timekpr logger
    if name.startswith("timekpr."):
        return logging.getLogger(name)
    else:
        return logging.getLogger(f"timekpr.{name}")


def get_log_level() -> LogLevel:
    """Get the current log level.

    Returns:
        The current LogLevel.
    """
    return _current_level


def set_log_level(level: LogLevel | int) -> None:
    """Set the log level for all handlers.

    Args:
        level: The new log level.
    """
    global _current_level

    if isinstance(level, int) and not isinstance(level, LogLevel):
        level = LogLevel.from_int(level)

    _current_level = level
    python_level = level.to_logging_level()

    if _root_logger is not None:
        _root_logger.setLevel(python_level)
        for handler in _root_logger.handlers:
            handler.setLevel(python_level)


def is_debug_enabled(level: LogLevel | int = LogLevel.DEBUG) -> bool:
    """Check if debug logging is enabled at the specified level.

    Args:
        level: The debug level to check against.

    Returns:
        True if the current log level allows the specified debug level.
    """
    if isinstance(level, int) and not isinstance(level, LogLevel):
        level = LogLevel.from_int(level)

    return level <= _current_level


def flush_handlers() -> None:
    """Flush all log handlers.

    This ensures all buffered log messages are written to their destinations.
    """
    if _root_logger is not None:
        for handler in _root_logger.handlers:
            handler.flush()


def is_logging_initialized() -> bool:
    """Check if logging has been initialized.

    Returns:
        True if setup_logging() has been called.
    """
    return _is_initialized
