"""
Backward-compatible logging module for timekpr-next.

This module provides the legacy logging API while internally using
Python's standard logging module via the new logger.py module.

DEPRECATED: This module is maintained for backward compatibility only.
New code should use the modern logging API from timekpr.common.log.logger:

    from timekpr.common.log.logger import get_logger, setup_logging

    logger = get_logger(__name__)
    logger.info("Message")

Created on Aug 28, 2018
@author: mjasnik

Updated as part of Milestone 2: Logging Modernization.
The legacy API is preserved but now delegates to standard logging.
"""

from __future__ import annotations

import warnings
from typing import Any

# Import constants and logger - try relative import first (for tests), fall back to package import
try:
    from common.constants import constants as cons
    from common.log.logger import (
        LogLevel,
        LogOwner,
        flush_handlers,
        get_log_level,
        get_logger,
        is_debug_enabled as _is_debug_enabled,
        is_logging_initialized,
        set_log_level,
        setup_logging,
    )
except ImportError:
    from timekpr.common.constants import constants as cons  # type: ignore[no-redef]
    from timekpr.common.log.logger import (  # type: ignore[no-redef]
        LogLevel,
        LogOwner,
        flush_handlers,
        get_log_level,
        get_logger,
        is_debug_enabled as _is_debug_enabled,
        is_logging_initialized,
        set_log_level,
        setup_logging,
    )

__all__ = [
    "setLogging",
    "isLoggingActive",
    "isDebugEnabled",
    "getLogLevel",
    "setLogLevel",
    "log",
    "autoFlushLogFile",
    "flushLogFile",
    "consoleOut",
]

# Module-level logger instance
_logger = get_logger("timekpr.legacy")

# Counter for auto-flush (preserved for API compatibility)
_LOG_PEND_FLUSH_CNT: int = 0


def _emit_deprecation_warning(old_func: str, new_func: str) -> None:
    """Emit a deprecation warning for legacy API usage.

    Args:
        old_func: Name of the deprecated function.
        new_func: Name of the recommended replacement.
    """
    # Only emit warnings in development mode to avoid log spam in production
    if cons.TK_DEV_ACTIVE:
        warnings.warn(
            f"{old_func}() is deprecated. Use {new_func} from timekpr.common.log.logger instead.",
            DeprecationWarning,
            stacklevel=3,
        )


def setLogging(pLogLevel: int, pLogDir: str, pWho: int, pUserName: str) -> None:
    """Set up logging configuration (legacy API).

    DEPRECATED: Use setup_logging() from timekpr.common.log.logger instead.

    Args:
        pLogLevel: The log level (TK_LOG_LEVEL_NONE, TK_LOG_LEVEL_INFO, etc.).
        pLogDir: The directory where log files will be stored.
        pWho: The log owner type.
        pUserName: The username for the log file.
    """
    _emit_deprecation_warning("setLogging", "setup_logging()")

    # Convert legacy parameters to new API
    level = LogLevel.from_int(pLogLevel)
    try:
        owner = LogOwner(pWho)
    except ValueError:
        owner = LogOwner.SERVER

    setup_logging(
        name="timekpr",
        level=level,
        log_dir=pLogDir,
        owner=owner,
        username=pUserName,
        use_journal=True,
        use_console=None,  # Auto-detect
        use_file=True,
    )


def isLoggingActive() -> bool:
    """Check if logging is active (legacy API).

    DEPRECATED: Use is_logging_initialized() from timekpr.common.log.logger instead.

    Returns:
        True if logging is active, False otherwise.
    """
    return is_logging_initialized()


def isDebugEnabled(pDebugLevel: int = cons.TK_LOG_LEVEL_DEBUG) -> bool:
    """Check if debug logging is enabled at the specified level (legacy API).

    DEPRECATED: Use is_debug_enabled() from timekpr.common.log.logger instead.

    Args:
        pDebugLevel: The debug level to check against.

    Returns:
        True if the current log level allows the specified debug level.
    """
    return _is_debug_enabled(pDebugLevel)


def getLogLevel() -> int:
    """Get the current log level (legacy API).

    DEPRECATED: Use get_log_level() from timekpr.common.log.logger instead.

    Returns:
        The current log level as an integer.
    """
    return int(get_log_level())


def setLogLevel(pLvl: int) -> None:
    """Set the log level (legacy API).

    DEPRECATED: Use set_log_level() from timekpr.common.log.logger instead.

    Args:
        pLvl: The new log level.
    """
    _emit_deprecation_warning("setLogLevel", "set_log_level()")
    set_log_level(pLvl)


def log(pLvl: int, pText: str) -> None:
    """Log a message at the specified level (legacy API).

    DEPRECATED: Use get_logger() and standard logging methods instead:
        logger = get_logger(__name__)
        logger.info("message")
        logger.debug("message")

    Args:
        pLvl: The log level for this message.
        pText: The message to log.
    """
    # Get the current log level to check if we should log
    current_level = get_log_level()

    # Only log if the message level is at or below the current level
    if pLvl <= current_level:
        # Get the root logger for legacy messages
        logger = get_logger("timekpr")

        # Map legacy levels to Python logging methods
        if pLvl == cons.TK_LOG_LEVEL_NONE:
            # NONE level shouldn't log anything, but if called, treat as critical
            logger.critical(pText)
        elif pLvl == cons.TK_LOG_LEVEL_INFO:
            logger.info(pText)
        elif pLvl == cons.TK_LOG_LEVEL_DEBUG:
            logger.debug(pText)
        elif pLvl == cons.TK_LOG_LEVEL_EXTRA_DEBUG:
            # Use the custom EXTRA_DEBUG level
            logger.log(LogLevel.EXTRA_DEBUG.to_logging_level(), pText)
        else:
            # Default to info for unknown levels
            logger.info(pText)


def autoFlushLogFile() -> None:
    """Automatically flush the log file based on poll time (legacy API).

    DEPRECATED: Standard logging handles flushing automatically.
    This function is kept for API compatibility but may be removed in the future.
    """
    global _LOG_PEND_FLUSH_CNT
    _LOG_PEND_FLUSH_CNT += 1

    # When the time has come, just flush the log file
    if _LOG_PEND_FLUSH_CNT >= cons.TK_POLLTIME:
        flushLogFile()


def flushLogFile() -> None:
    """Flush the log buffer to the log file (legacy API).

    DEPRECATED: Standard logging handles flushing automatically.
    This function is kept for API compatibility.
    """
    global _LOG_PEND_FLUSH_CNT
    _LOG_PEND_FLUSH_CNT = 0
    flush_handlers()


def consoleOut(*args: Any) -> None:
    """Print everything passed to console (legacy API).

    DEPRECATED: Use print() directly or logger.info() for logged output.

    Args:
        *args: Arguments to print.
    """
    print(*args)
