"""
Logging package for timekpr-next.

This package provides logging functionality for the application.

Modern API (recommended):
    from timekpr.common.log.logger import get_logger, setup_logging

    setup_logging(name="timekpr", level=LogLevel.INFO, log_dir="/var/log/timekpr")
    logger = get_logger(__name__)
    logger.info("Application started")

Legacy API (deprecated, for backward compatibility):
    from timekpr.common.log import log

    log.setLogging(cons.TK_LOG_LEVEL_INFO, "/var/log/timekpr", cons.TK_LOG_OWNER_SRV, "")
    log.log(cons.TK_LOG_LEVEL_INFO, "Application started")
"""

# Import with fallback - try relative import first (for tests), fall back to package import
try:
    # Re-export the legacy module for backward compatibility
    from common.log import log

    # Re-export key functions from the modern API for convenience
    from common.log.logger import (
        LogLevel,
        LogOwner,
        flush_handlers,
        get_log_level,
        get_logger,
        is_debug_enabled,
        is_logging_initialized,
        set_log_level,
        setup_logging,
    )
except ImportError:
    # Fallback for package import
    from timekpr.common.log import log  # type: ignore[no-redef]
    from timekpr.common.log.logger import (  # type: ignore[no-redef]
        LogLevel,
        LogOwner,
        flush_handlers,
        get_log_level,
        get_logger,
        is_debug_enabled,
        is_logging_initialized,
        set_log_level,
        setup_logging,
    )

__all__ = [
    # Legacy module
    "log",
    # Modern API
    "LogLevel",
    "LogOwner",
    "get_logger",
    "setup_logging",
    "get_log_level",
    "set_log_level",
    "is_debug_enabled",
    "is_logging_initialized",
    "flush_handlers",
]
