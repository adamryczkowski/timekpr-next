"""
D-Bus abstraction layer for timekpr-next.

This module provides abstract interfaces and factory functions for D-Bus
communication, allowing the application to switch between dbus-python
and dbus-fast implementations.

Created as part of Milestone 3: D-Bus Modernization.
"""

from __future__ import annotations

from common.dbus.factory import (
    create_admin_client,
    create_user_client,
    is_dbus_fast_enabled,
)
from common.dbus.interfaces import (
    TimekprAdminClientInterface,
    TimekprUserClientInterface,
)

__all__ = [
    "TimekprAdminClientInterface",
    "TimekprUserClientInterface",
    "create_admin_client",
    "create_user_client",
    "is_dbus_fast_enabled",
]
