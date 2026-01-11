"""
dbus-fast implementation of D-Bus client interfaces for timekpr-next.

This module provides modern async D-Bus client implementations using
the dbus-fast library instead of the legacy dbus-python.

Created as part of Milestone 3: D-Bus Modernization.
"""

from __future__ import annotations

from client.interface.dbus_fast.administration import (
    TimekprAdminClientDBusFast,
)
from client.interface.dbus_fast.daemon import (
    TimekprUserClientDBusFast,
)

__all__ = [
    "TimekprAdminClientDBusFast",
    "TimekprUserClientDBusFast",
]
