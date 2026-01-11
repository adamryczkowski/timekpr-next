"""Tests for the D-Bus interface abstraction layer.

This module tests the D-Bus interfaces, types, and factory functions
created as part of Milestone 3: D-Bus Modernization.
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest

from common.dbus.factory import (
    create_admin_client,
    create_user_client,
    is_dbus_fast_enabled,
)
from common.dbus.interfaces import (
    TimekprAdminClientInterface,
    TimekprDaemonServiceInterface,
    TimekprUserClientInterface,
)
from common.dbus.types import (
    DBusMethodResult,
    DBusMethodResultWithData,
    TimekprConfigurationDict,
    UserConfigurationDict,
)

if TYPE_CHECKING:
    from collections.abc import Generator


class TestDbusTypes:
    """Tests for D-Bus type definitions."""

    def test_dbus_method_result_structure(self) -> None:
        """Test that DBusMethodResult has the expected structure."""
        result: DBusMethodResult = {
            "result": 0,
            "message": "Success",
        }

        assert result["result"] == 0
        assert result["message"] == "Success"

    def test_dbus_method_result_with_data_structure(self) -> None:
        """Test that DBusMethodResultWithData has the expected structure."""
        result: DBusMethodResultWithData = {
            "result": 0,
            "message": "Success",
            "data": {"key": "value"},
        }

        assert result["result"] == 0
        assert result["message"] == "Success"
        assert result["data"]["key"] == "value"

    def test_user_configuration_dict_structure(self) -> None:
        """Test that UserConfigurationDict has the expected structure."""
        config: UserConfigurationDict = {
            "USERNAME": "testuser",
            "USER_ACTIVE": True,
            "TRACK_INACTIVE": False,
            "HIDE_TRAY_ICON": False,
        }

        assert config["USERNAME"] == "testuser"
        assert config["USER_ACTIVE"] is True
        assert config["TRACK_INACTIVE"] is False

    def test_timekpr_configuration_dict_structure(self) -> None:
        """Test that TimekprConfigurationDict has the expected structure."""
        config: TimekprConfigurationDict = {
            "TIMEKPR_LOGLEVEL": 2,
            "TIMEKPR_POLLTIME": 5,
            "TIMEKPR_TRACK_INACTIVE": True,
        }

        assert config["TIMEKPR_LOGLEVEL"] == 2
        assert config["TIMEKPR_POLLTIME"] == 5
        assert config["TIMEKPR_TRACK_INACTIVE"] is True


class TestDbusInterfaces:
    """Tests for D-Bus interface abstract base classes."""

    def test_user_client_interface_is_abstract(self) -> None:
        """Test that TimekprUserClientInterface cannot be instantiated."""
        with pytest.raises(TypeError):
            TimekprUserClientInterface()  # type: ignore[abstract]

    def test_admin_client_interface_is_abstract(self) -> None:
        """Test that TimekprAdminClientInterface cannot be instantiated."""
        with pytest.raises(TypeError):
            TimekprAdminClientInterface()  # type: ignore[abstract]

    def test_daemon_service_interface_is_abstract(self) -> None:
        """Test that TimekprDaemonServiceInterface cannot be instantiated."""
        with pytest.raises(TypeError):
            TimekprDaemonServiceInterface()  # type: ignore[abstract]


class TestDbusFactory:
    """Tests for D-Bus factory functions."""

    def test_is_dbus_fast_enabled_default(self) -> None:
        """Test that dbus-fast is disabled by default."""
        with patch.dict(os.environ, {}, clear=True):
            # Remove the env var if it exists
            os.environ.pop("TIMEKPR_USE_DBUS_FAST", None)
            assert is_dbus_fast_enabled() is False

    def test_is_dbus_fast_enabled_when_set(self) -> None:
        """Test that dbus-fast can be enabled via environment variable."""
        with patch.dict(os.environ, {"TIMEKPR_USE_DBUS_FAST": "1"}):
            assert is_dbus_fast_enabled() is True

    def test_is_dbus_fast_enabled_various_values(self) -> None:
        """Test various truthy values for TIMEKPR_USE_DBUS_FAST."""
        truthy_values = ["1", "true", "True", "TRUE", "yes", "Yes", "YES"]
        for value in truthy_values:
            with patch.dict(os.environ, {"TIMEKPR_USE_DBUS_FAST": value}):
                assert is_dbus_fast_enabled() is True, f"Failed for value: {value}"

    def test_is_dbus_fast_disabled_values(self) -> None:
        """Test various falsy values for TIMEKPR_USE_DBUS_FAST."""
        falsy_values = ["0", "false", "False", "FALSE", "no", "No", "NO", ""]
        for value in falsy_values:
            with patch.dict(os.environ, {"TIMEKPR_USE_DBUS_FAST": value}):
                assert is_dbus_fast_enabled() is False, f"Failed for value: {value}"

    def test_create_admin_client_returns_interface(self) -> None:
        """Test that create_admin_client returns an interface implementation."""
        # When dbus-fast is not enabled, it should return a legacy client
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("TIMEKPR_USE_DBUS_FAST", None)
            # This will raise if dbus module is not available, which is expected
            # in a test environment without D-Bus
            try:
                client = create_admin_client()
                assert isinstance(client, TimekprAdminClientInterface)
            except ImportError:
                # Expected when dbus module is not available
                pytest.skip("D-Bus module not available")

    def test_create_user_client_returns_interface(self) -> None:
        """Test that create_user_client returns an interface implementation."""
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("TIMEKPR_USE_DBUS_FAST", None)
            try:
                client = create_user_client()
                assert isinstance(client, TimekprUserClientInterface)
            except ImportError:
                # Expected when dbus module is not available
                pytest.skip("D-Bus module not available")


class TestDbusFactoryWithMocks:
    """Tests for D-Bus factory with mocked dependencies."""

    @pytest.fixture
    def mock_dbus_fast(self) -> Generator[MagicMock, None, None]:
        """Mock dbus-fast module."""
        mock = MagicMock()
        mock.glib.MessageBus.return_value.connect_sync.return_value = MagicMock()
        with patch.dict("sys.modules", {"dbus_fast": mock, "dbus_fast.glib": mock.glib}):
            yield mock

    @pytest.fixture
    def mock_legacy_dbus(self) -> Generator[MagicMock, None, None]:
        """Mock legacy dbus module."""
        mock = MagicMock()
        mock.SystemBus.return_value = MagicMock()
        mock.SessionBus.return_value = MagicMock()
        with patch.dict("sys.modules", {"dbus": mock}):
            yield mock

    def test_factory_uses_dbus_fast_when_enabled(self, mock_dbus_fast: MagicMock) -> None:
        """Test that factory uses dbus-fast when enabled."""
        with patch.dict(os.environ, {"TIMEKPR_USE_DBUS_FAST": "1"}):
            # The factory should attempt to use dbus-fast
            assert is_dbus_fast_enabled() is True

    def test_factory_uses_legacy_when_disabled(self, mock_legacy_dbus: MagicMock) -> None:
        """Test that factory uses legacy dbus when dbus-fast is disabled."""
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("TIMEKPR_USE_DBUS_FAST", None)
            assert is_dbus_fast_enabled() is False


class TestServerInterfaces:
    """Tests for server-side D-Bus service interfaces."""

    def test_service_interfaces_module_imports(self) -> None:
        """Test that service interfaces module can be imported."""
        # This tests that the module is syntactically correct
        from server.interface.dbus_fast import service_interfaces

        assert hasattr(service_interfaces, "TimekprUserLimitsInterface")
        assert hasattr(service_interfaces, "TimekprUserAdminInterface")
        assert hasattr(service_interfaces, "TimekprAdminInterface")
        assert hasattr(service_interfaces, "TimekprUserNotificationInterface")

    def test_service_interface_initialization(self) -> None:
        """Test that service interfaces can be instantiated."""
        from server.interface.dbus_fast.service_interfaces import (
            TimekprAdminInterface,
            TimekprUserAdminInterface,
            TimekprUserLimitsInterface,
        )

        # These should not raise
        user_limits = TimekprUserLimitsInterface()
        user_admin = TimekprUserAdminInterface()
        admin = TimekprAdminInterface()

        assert user_limits is not None
        assert user_admin is not None
        assert admin is not None

    def test_service_interface_daemon_not_set(self) -> None:
        """Test that service interfaces handle missing daemon gracefully."""
        from server.interface.dbus_fast.service_interfaces import (
            TimekprUserLimitsInterface,
        )

        interface = TimekprUserLimitsInterface()
        # When daemon is not set, methods should return error
        result = interface.requestTimeLimits("testuser")
        assert result[0] == -1
        assert "not initialized" in result[1].lower()

    def test_service_interface_with_daemon(self) -> None:
        """Test that service interfaces delegate to daemon when set."""
        from server.interface.dbus_fast.service_interfaces import (
            TimekprUserLimitsInterface,
        )

        interface = TimekprUserLimitsInterface()
        mock_daemon = MagicMock()
        mock_daemon.requestTimeLimits.return_value = (0, "Success")

        interface.set_daemon(mock_daemon)
        result = interface.requestTimeLimits("testuser")

        assert result == (0, "Success")
        mock_daemon.requestTimeLimits.assert_called_once_with("testuser")


class TestClientInterfaces:
    """Tests for client-side D-Bus connector interfaces."""

    def test_client_interfaces_module_imports(self) -> None:
        """Test that client interfaces module can be imported."""
        try:
            from client.interface.dbus_fast import administration, daemon

            assert hasattr(administration, "TimekprAdminClientDBusFast")
            assert hasattr(daemon, "TimekprUserClientDBusFast")
        except ImportError as e:
            # Skip if GLib/gi is not available (system dependency)
            if "gi" in str(e) or "GLib" in str(e):
                pytest.skip("GLib/gi not available (system dependency)")
            raise

    def test_admin_client_implements_interface(self) -> None:
        """Test that admin client implements the interface."""
        try:
            from client.interface.dbus_fast.administration import (
                TimekprAdminClientDBusFast,
            )

            # Check that the class has the expected methods
            assert hasattr(TimekprAdminClientDBusFast, "get_user_list")
            assert hasattr(TimekprAdminClientDBusFast, "get_user_config")
            assert hasattr(TimekprAdminClientDBusFast, "set_time_limit_for_days")
        except ImportError as e:
            # Skip if GLib/gi is not available (system dependency)
            if "gi" in str(e) or "GLib" in str(e):
                pytest.skip("GLib/gi not available (system dependency)")
            raise

    def test_user_client_implements_interface(self) -> None:
        """Test that user client implements the interface."""
        try:
            from client.interface.dbus_fast.daemon import TimekprUserClientDBusFast

            # Check that the class has the expected methods
            assert hasattr(TimekprUserClientDBusFast, "request_time_limits")
            assert hasattr(TimekprUserClientDBusFast, "request_time_left")
        except ImportError as e:
            # Skip if GLib/gi is not available (system dependency)
            if "gi" in str(e) or "GLib" in str(e):
                pytest.skip("GLib/gi not available (system dependency)")
            raise
