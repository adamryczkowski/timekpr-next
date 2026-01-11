"""
Factory functions for D-Bus client creation.

This module provides factory functions that create the appropriate D-Bus
client implementation based on the TIMEKPR_USE_DBUS_FAST environment variable.

Created as part of Milestone 3: D-Bus Modernization.
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from timekpr.common.dbus.interfaces import (
        TimekprAdminClientInterface,
        TimekprUserClientInterface,
    )

# Environment variable to enable dbus-fast implementation
DBUS_FAST_ENV_VAR = "TIMEKPR_USE_DBUS_FAST"


def is_dbus_fast_enabled() -> bool:
    """Check if dbus-fast implementation is enabled.

    The dbus-fast implementation is enabled when the TIMEKPR_USE_DBUS_FAST
    environment variable is set to "1", "true", or "yes" (case-insensitive).

    Returns:
        True if dbus-fast is enabled, False otherwise.
    """
    value = os.environ.get(DBUS_FAST_ENV_VAR, "").lower()
    return value in ("1", "true", "yes")


def is_dbus_fast_available() -> bool:
    """Check if dbus-fast library is available.

    Returns:
        True if dbus-fast can be imported, False otherwise.
    """
    try:
        import dbus_fast  # noqa: F401

        return True
    except ImportError:
        return False


def create_admin_client() -> TimekprAdminClientInterface:
    """Create an admin D-Bus client.

    Creates either a dbus-fast or dbus-python based admin client
    depending on the TIMEKPR_USE_DBUS_FAST environment variable.

    Returns:
        An instance implementing TimekprAdminClientInterface.

    Raises:
        ImportError: If dbus-fast is requested but not available.
    """
    if is_dbus_fast_enabled():
        if not is_dbus_fast_available():
            raise ImportError(
                "dbus-fast is not available. Install it with: pip install dbus-fast or: apt install python3-dbus-fast"
            )
        from timekpr.client.interface.dbus_fast.administration import (
            TimekprAdminConnectorFast,
        )

        return TimekprAdminConnectorFast()
    else:
        # Use the legacy dbus-python implementation
        from timekpr.client.interface.dbus.administration import timekprAdminConnector

        return timekprAdminConnector()  # type: ignore[return-value]


def create_user_client() -> TimekprUserClientInterface:
    """Create a user D-Bus client.

    Creates either a dbus-fast or dbus-python based user client
    depending on the TIMEKPR_USE_DBUS_FAST environment variable.

    Returns:
        An instance implementing TimekprUserClientInterface.

    Raises:
        ImportError: If dbus-fast is requested but not available.
    """
    if is_dbus_fast_enabled():
        if not is_dbus_fast_available():
            raise ImportError(
                "dbus-fast is not available. Install it with: pip install dbus-fast or: apt install python3-dbus-fast"
            )
        from timekpr.client.interface.dbus_fast.daemon import (
            TimekprUserConnectorFast,
        )

        return TimekprUserConnectorFast()
    else:
        # Use the legacy dbus-python implementation
        from timekpr.client.interface.dbus.daemon import timekprClientConnector

        return timekprClientConnector()  # type: ignore[return-value]


def get_dbus_implementation_info() -> dict[str, object]:
    """Get information about the current D-Bus implementation.

    Returns:
        A dictionary with implementation details:
        - implementation: "dbus-fast" or "dbus-python"
        - dbus_fast_enabled: Whether dbus-fast is enabled via env var
        - dbus_fast_available: Whether dbus-fast library is available
        - env_var: The environment variable name
    """
    return {
        "implementation": "dbus-fast" if is_dbus_fast_enabled() else "dbus-python",
        "dbus_fast_enabled": is_dbus_fast_enabled(),
        "dbus_fast_available": is_dbus_fast_available(),
        "env_var": DBUS_FAST_ENV_VAR,
    }
