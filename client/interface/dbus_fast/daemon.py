"""
dbus-fast implementation of the user D-Bus client for timekpr-next.

This module provides a modern async D-Bus user client implementation
using the dbus-fast library with GLib main loop integration.

Created as part of Milestone 3: D-Bus Modernization.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from gi.repository import GLib

from timekpr.common.constants import constants as cons
from timekpr.common.constants import messages as msg
from timekpr.common.dbus.interfaces import TimekprUserClientInterface
from timekpr.common.log import log
from timekpr.common.utils import misc

# dbus-fast imports - these are optional and only used when dbus-fast is enabled
DBUS_FAST_AVAILABLE = False
try:
    from dbus_fast import BusType
    from dbus_fast.glib import MessageBus

    DBUS_FAST_AVAILABLE = True
except ImportError:
    pass

if TYPE_CHECKING:
    from dbus_fast import BusType as BusTypeType
    from dbus_fast.glib import MessageBus as MessageBusType
    from dbus_fast.glib import ProxyObject as ProxyObjectType


class TimekprUserConnectorFast(TimekprUserClientInterface):
    """dbus-fast implementation of the user D-Bus client.

    This class provides the same interface as timekprClientConnector but
    uses dbus-fast instead of dbus-python for D-Bus communication.
    """

    def __init__(self) -> None:
        """Initialize the user connector."""
        if not DBUS_FAST_AVAILABLE:
            raise ImportError(
                "dbus-fast is not available. Install it with: pip install dbus-fast or: apt install python3-dbus-fast"
            )

        # Connection state
        self._retry_timeout_secs = 3
        self._retry_count_left = 5
        self._init_failed = False

        # D-Bus objects
        self._bus: MessageBusType | None = None
        self._proxy_object: ProxyObjectType | None = None
        self._user_limits_interface: Any = None
        self._user_session_interface: Any = None

    def _get_bus_type(self) -> BusTypeType:
        """Get the appropriate bus type based on configuration."""
        if cons.TK_DEV_ACTIVE and cons.TK_DEV_BUS == "ses":
            return BusType.SESSION
        return BusType.SYSTEM

    def init_connection(self, try_once: bool, reschedule: bool = False) -> None:
        """Initialize connection to the timekpr D-Bus service."""
        if reschedule:
            self._proxy_object = None
            self._user_limits_interface = None
            self._user_session_interface = None
            self._retry_count_left = 5
            self._init_failed = False
            if self._bus is not None:
                self._bus.disconnect()
                self._bus = None

        if self._proxy_object is None:
            try:
                misc.measureDBUSTimeElapsed(pStart=True)

                # Connect to the bus using GLib integration
                self._bus = MessageBus(bus_type=self._get_bus_type()).connect_sync()

                # Get the proxy object with introspection
                introspection = self._bus.introspect_sync(
                    cons.TK_DBUS_BUS_NAME,
                    cons.TK_DBUS_SERVER_PATH,
                )
                self._proxy_object = self._bus.get_proxy_object(
                    cons.TK_DBUS_BUS_NAME,
                    cons.TK_DBUS_SERVER_PATH,
                    introspection,
                )

                misc.measureDBUSTimeElapsed(
                    pStop=True,
                    pPrintToConsole=True,
                    pDbusIFName=cons.TK_DBUS_BUS_NAME,
                )
            except Exception as e:
                self._proxy_object = None
                log.consoleOut(
                    f"FAILED to obtain connection to timekpr: {e}\nPlease check that timekpr daemon is working."
                )

        if self._proxy_object is not None and self._user_limits_interface is None:
            try:
                misc.measureDBUSTimeElapsed(pStart=True)
                self._user_limits_interface = self._proxy_object.get_interface(cons.TK_DBUS_USER_LIMITS_INTERFACE)
                misc.measureDBUSTimeElapsed(
                    pStop=True,
                    pPrintToConsole=True,
                    pDbusIFName=cons.TK_DBUS_USER_LIMITS_INTERFACE,
                )
            except Exception as e:
                self._user_limits_interface = None
                log.consoleOut(
                    f"FAILED to connect to timekpr user limits interface: {e}\n"
                    "Please check that timekpr daemon is working."
                )

        if self._proxy_object is not None and self._user_session_interface is None:
            try:
                misc.measureDBUSTimeElapsed(pStart=True)
                self._user_session_interface = self._proxy_object.get_interface(
                    cons.TK_DBUS_USER_SESSION_ATTRIBUTE_INTERFACE
                )
                misc.measureDBUSTimeElapsed(
                    pStop=True,
                    pPrintToConsole=True,
                    pDbusIFName=cons.TK_DBUS_USER_SESSION_ATTRIBUTE_INTERFACE,
                )
            except Exception as e:
                self._user_session_interface = None
                log.consoleOut(
                    f"FAILED to connect to timekpr user session interface: {e}\n"
                    "Please check that timekpr daemon is working."
                )

        # Retry logic
        if self._user_limits_interface is None or self._user_session_interface is None:
            if self._retry_count_left > 0 and not try_once:
                log.consoleOut(
                    f"connection failed, {self._retry_count_left} attempts left, "
                    f"will retry in {self._retry_timeout_secs} seconds"
                )
                self._retry_count_left -= 1
                GLib.timeout_add_seconds(3, self.init_connection, try_once)
            else:
                self._init_failed = True

    def is_connected(self) -> tuple[bool, bool]:
        """Check if connected to the D-Bus service."""
        is_connected = not (self._user_limits_interface is None or self._user_session_interface is None)
        return is_connected, not self._init_failed

    def _format_exception(self, exception_str: str, file_path: str, func_name: str) -> tuple[int, str]:
        """Format exception and return error tuple."""
        if "org.freedesktop.DBus.Error.AccessDenied" in exception_str:
            result = -1
            message = msg.getTranslation("TK_MSG_DBUS_COMMUNICATION_COMMAND_FAILED")
        else:
            result = -1
            message = msg.getTranslation("TK_MSG_UNEXPECTED_ERROR") % (
                f'"{exception_str}" in "{file_path}.{func_name}"'
            )
        log.log(
            cons.TK_LOG_LEVEL_INFO,
            f'ERROR: "{exception_str}" in "{file_path}.{func_name}"',
        )
        return result, message

    def _init_return_codes(self, init_error: bool, call_error: bool) -> tuple[int, str]:
        """Initialize return codes for calls."""
        if init_error:
            return -2, msg.getTranslation("TK_MSG_STATUS_INTERFACE_NOTREADY")
        elif call_error:
            return -1, msg.getTranslation("TK_MSG_DBUS_COMMUNICATION_COMMAND_NOT_ACCEPTED")
        return 0, ""

    def request_time_limits(self, username: str) -> tuple[int, str]:
        """Request time limits for a user."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_limits_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_limits_interface.call_request_time_limits_sync(username)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.request_time_limits.__name__)
                self.init_connection(False, True)

        return result, message

    def request_time_left(self, username: str) -> tuple[int, str]:
        """Request time left for a user."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_limits_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_limits_interface.call_request_time_left_sync(username)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.request_time_left.__name__)
                self.init_connection(False, True)

        return result, message

    def process_user_session_attributes(
        self,
        username: str,
        what: str,
        key: str,
        value: str,
    ) -> tuple[int, str]:
        """Process user session attributes."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_session_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_session_interface.call_process_user_session_attributes_sync(
                    username, what, key, value
                )
            except Exception as ex:
                result, message = self._format_exception(
                    str(ex), __name__, self.process_user_session_attributes.__name__
                )
                self.init_connection(False, True)

        return result, message
