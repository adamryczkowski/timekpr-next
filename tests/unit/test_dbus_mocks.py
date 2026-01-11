"""Tests for the D-Bus mock infrastructure.

These tests verify that the mock D-Bus infrastructure works correctly
and can be used for testing D-Bus-dependent code.
"""

from __future__ import annotations

import pytest

from tests.fixtures.dbus_mocks import (
    MockDBusConnection,
    MockDBusInterface,
    create_mock_dbus_module,
)


class TestMockDBusInterface:
    """Tests for MockDBusInterface."""

    @pytest.mark.unit
    def test_interface_creation(self) -> None:
        """Verify that MockDBusInterface can be created."""
        interface = MockDBusInterface("org.freedesktop.timekpr")
        assert interface.interface_name == "org.freedesktop.timekpr"

    @pytest.mark.unit
    def test_set_and_call_method(self) -> None:
        """Verify that methods can be set and called."""
        interface = MockDBusInterface()
        interface.set_method_return("GetUserInfo", {"username": "testuser"})

        result = interface.call_method("GetUserInfo", "testuser")

        assert result == {"username": "testuser"}

    @pytest.mark.unit
    def test_method_calls_are_recorded(self) -> None:
        """Verify that method calls are recorded."""
        interface = MockDBusInterface()
        interface.call_method("Method1", "arg1", "arg2")
        interface.call_method("Method2", key="value")

        calls = interface.get_method_calls()

        assert len(calls) == 2
        assert calls[0] == ("Method1", ("arg1", "arg2"), {})
        assert calls[1] == ("Method2", (), {"key": "value"})

    @pytest.mark.unit
    def test_filter_method_calls(self) -> None:
        """Verify that method calls can be filtered by name."""
        interface = MockDBusInterface()
        interface.call_method("Method1")
        interface.call_method("Method2")
        interface.call_method("Method1")

        calls = interface.get_method_calls("Method1")

        assert len(calls) == 2
        assert all(name == "Method1" for name, _, _ in calls)

    @pytest.mark.unit
    def test_reset_clears_state(self) -> None:
        """Verify that reset clears all state."""
        interface = MockDBusInterface()
        interface.set_method_return("Method", "value")
        interface.call_method("Method")

        interface.reset()

        assert interface.get_method_calls() == []
        assert interface.call_method("Method") is None


class TestMockDBusConnection:
    """Tests for MockDBusConnection."""

    @pytest.mark.unit
    def test_connection_creation(self) -> None:
        """Verify that MockDBusConnection can be created."""
        conn = MockDBusConnection("session")
        assert conn.bus_type == "session"
        assert conn.is_connected()

    @pytest.mark.unit
    def test_get_interface(self) -> None:
        """Verify that interfaces can be retrieved."""
        conn = MockDBusConnection()
        interface = conn.get_interface(
            "org.freedesktop.timekpr",
            "/org/freedesktop/timekpr",
            "org.freedesktop.timekpr.Interface",
        )

        assert isinstance(interface, MockDBusInterface)

    @pytest.mark.unit
    def test_same_interface_returned(self) -> None:
        """Verify that the same interface is returned for the same path."""
        conn = MockDBusConnection()
        interface1 = conn.get_interface("bus", "/path", "iface")
        interface2 = conn.get_interface("bus", "/path", "iface")

        assert interface1 is interface2

    @pytest.mark.unit
    def test_disconnect_and_connect(self) -> None:
        """Verify that connection state can be toggled."""
        conn = MockDBusConnection()

        assert conn.is_connected()
        conn.disconnect()
        assert not conn.is_connected()
        conn.connect()
        assert conn.is_connected()

    @pytest.mark.unit
    def test_reset_clears_interfaces(self) -> None:
        """Verify that reset clears all interfaces."""
        conn = MockDBusConnection()
        conn.get_interface("bus", "/path", "iface")
        conn.disconnect()

        conn.reset()

        assert conn.is_connected()
        # Getting the same interface should create a new one
        interface = conn.get_interface("bus", "/path", "iface")
        assert interface.get_method_calls() == []


class TestCreateMockDbusModule:
    """Tests for create_mock_dbus_module."""

    @pytest.mark.unit
    def test_mock_module_has_session_bus(self) -> None:
        """Verify that mock module has SessionBus."""
        mock_dbus = create_mock_dbus_module()

        session_bus = mock_dbus.SessionBus()

        assert isinstance(session_bus, MockDBusConnection)
        assert session_bus.bus_type == "session"

    @pytest.mark.unit
    def test_mock_module_has_system_bus(self) -> None:
        """Verify that mock module has SystemBus."""
        mock_dbus = create_mock_dbus_module()

        system_bus = mock_dbus.SystemBus()

        assert isinstance(system_bus, MockDBusConnection)
        assert system_bus.bus_type == "system"

    @pytest.mark.unit
    def test_mock_module_has_type_wrappers(self) -> None:
        """Verify that mock module has D-Bus type wrappers."""
        mock_dbus = create_mock_dbus_module()

        assert mock_dbus.String is str
        assert mock_dbus.Int32 is int
        assert mock_dbus.Boolean is bool
        assert mock_dbus.Array is list
        assert mock_dbus.Dictionary is dict
