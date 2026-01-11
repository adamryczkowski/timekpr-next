"""D-Bus mock infrastructure for testing.

This module provides mock implementations of D-Bus connections and interfaces
to enable unit testing without requiring a real D-Bus session.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock


class MockDBusInterface:
    """Mock D-Bus interface for testing.

    This class simulates a D-Bus interface, allowing tests to verify
    method calls and return predefined responses.
    """

    def __init__(self, interface_name: str = "org.freedesktop.timekpr") -> None:
        """Initialize the mock interface.

        Args:
            interface_name: The D-Bus interface name to mock.
        """
        self.interface_name = interface_name
        self._method_returns: dict[str, Any] = {}
        self._method_calls: list[tuple[str, tuple[Any, ...], dict[str, Any]]] = []

    def set_method_return(self, method_name: str, return_value: Any) -> None:
        """Set the return value for a method.

        Args:
            method_name: The name of the method.
            return_value: The value to return when the method is called.
        """
        self._method_returns[method_name] = return_value

    def call_method(self, method_name: str, *args: Any, **kwargs: Any) -> Any:
        """Call a method on the mock interface.

        Args:
            method_name: The name of the method to call.
            *args: Positional arguments to pass to the method.
            **kwargs: Keyword arguments to pass to the method.

        Returns:
            The predefined return value for the method, or None if not set.
        """
        self._method_calls.append((method_name, args, kwargs))
        return self._method_returns.get(method_name)

    def get_method_calls(self, method_name: str | None = None) -> list[tuple[str, tuple[Any, ...], dict[str, Any]]]:
        """Get the list of method calls made to this interface.

        Args:
            method_name: If provided, filter calls to this method only.

        Returns:
            List of (method_name, args, kwargs) tuples.
        """
        if method_name is None:
            return self._method_calls.copy()
        return [(name, args, kwargs) for name, args, kwargs in self._method_calls if name == method_name]

    def reset(self) -> None:
        """Reset the mock interface state."""
        self._method_calls.clear()
        self._method_returns.clear()


class MockDBusConnection:
    """Mock D-Bus connection for testing.

    This class simulates a D-Bus connection, allowing tests to create
    mock interfaces and verify connection behavior.
    """

    def __init__(self, bus_type: str = "session") -> None:
        """Initialize the mock connection.

        Args:
            bus_type: The type of bus ("session" or "system").
        """
        self.bus_type = bus_type
        self._interfaces: dict[str, MockDBusInterface] = {}
        self._connected = True

    def get_interface(
        self,
        bus_name: str,
        object_path: str,
        interface_name: str,
    ) -> MockDBusInterface:
        """Get or create a mock interface.

        Args:
            bus_name: The D-Bus bus name.
            object_path: The D-Bus object path.
            interface_name: The D-Bus interface name.

        Returns:
            A MockDBusInterface instance.
        """
        key = f"{bus_name}:{object_path}:{interface_name}"
        if key not in self._interfaces:
            self._interfaces[key] = MockDBusInterface(interface_name)
        return self._interfaces[key]

    def is_connected(self) -> bool:
        """Check if the connection is active.

        Returns:
            True if connected, False otherwise.
        """
        return self._connected

    def disconnect(self) -> None:
        """Disconnect the mock connection."""
        self._connected = False

    def connect(self) -> None:
        """Reconnect the mock connection."""
        self._connected = True

    def reset(self) -> None:
        """Reset all interfaces and connection state."""
        for interface in self._interfaces.values():
            interface.reset()
        self._interfaces.clear()
        self._connected = True


def create_mock_dbus_module() -> MagicMock:
    """Create a mock dbus module for patching.

    This function creates a MagicMock that can be used to patch the
    dbus module in tests.

    Returns:
        A MagicMock configured to simulate the dbus module.
    """
    mock_dbus = MagicMock()
    mock_dbus.SessionBus.return_value = MockDBusConnection("session")
    mock_dbus.SystemBus.return_value = MockDBusConnection("system")
    mock_dbus.PROPERTIES_IFACE = "org.freedesktop.DBus.Properties"
    mock_dbus.String = str
    mock_dbus.Int32 = int
    mock_dbus.Boolean = bool
    mock_dbus.Array = list
    mock_dbus.Dictionary = dict
    return mock_dbus
