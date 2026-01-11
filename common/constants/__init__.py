"""
Constants package for timekpr-next.

This package provides all constants, messages, and type definitions
used throughout the application.

Modules:
    constants: Application constants and configuration values
    messages: Localized message strings
    types: TypedDict definitions for D-Bus return types

Example:
    from common.constants import constants as cons
    from common.constants import messages as msg

    log_level = cons.TK_LOG_LEVEL_INFO
    message = msg.getTranslation("TK_MSG_NOTIFICATION_TITLE")
"""

# Re-export commonly used items for convenience
from common.constants.constants import (
    TK_VERSION,
    TK_DEV_ACTIVE,
    TK_LOG_LEVEL_INFO,
    TK_LOG_LEVEL_DEBUG,
    TK_LOG_LEVEL_EXTRA_DEBUG,
    getNotificationPrioriy,
)

__all__ = [
    # Version
    "TK_VERSION",
    "TK_DEV_ACTIVE",
    # Log levels
    "TK_LOG_LEVEL_INFO",
    "TK_LOG_LEVEL_DEBUG",
    "TK_LOG_LEVEL_EXTRA_DEBUG",
    # Functions
    "getNotificationPrioriy",
]
