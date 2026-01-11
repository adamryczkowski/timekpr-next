"""
Common package for timekpr-next.

This package provides shared functionality used by both the client and server
components of timekpr-next, including:

- constants: Application constants, messages, and type definitions
- dbus: D-Bus abstraction layer for client-server communication
- log: Logging functionality with systemd journal integration
- models: Dataclass-based data models
- utils: Utility functions for configuration, notifications, and misc operations

Example:
    from common.constants import constants as cons
    from common.log import log
    from common.models import UserData, TimeLimit
"""

__all__ = [
    "constants",
    "dbus",
    "log",
    "models",
    "utils",
]
