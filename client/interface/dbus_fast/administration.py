"""
dbus-fast implementation of the admin D-Bus client for timekpr-next.

This module provides a modern async D-Bus admin client implementation
using the dbus-fast library with GLib main loop integration.

Created as part of Milestone 3: D-Bus Modernization.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from gi.repository import GLib

from timekpr.common.constants import constants as cons
from timekpr.common.constants import messages as msg
from timekpr.common.dbus.interfaces import TimekprAdminClientInterface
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


class TimekprAdminConnectorFast(TimekprAdminClientInterface):
    """dbus-fast implementation of the admin D-Bus client.

    This class provides the same interface as timekprAdminConnector but
    uses dbus-fast instead of dbus-python for D-Bus communication.
    """

    def __init__(self) -> None:
        """Initialize the admin connector."""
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
        self._user_admin_interface: Any = None
        self._admin_interface: Any = None

    def _get_bus_type(self) -> BusTypeType:
        """Get the appropriate bus type based on configuration."""
        if cons.TK_DEV_ACTIVE and cons.TK_DEV_BUS == "ses":
            return BusType.SESSION
        return BusType.SYSTEM

    def init_connection(self, try_once: bool, reschedule: bool = False) -> None:
        """Initialize connection to the timekpr D-Bus service."""
        if reschedule:
            self._proxy_object = None
            self._user_admin_interface = None
            self._admin_interface = None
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
                    f"FAILED to obtain connection to timekpr: {e}\n"
                    "Please check that timekpr daemon is working and you have "
                    "sufficient permissions to access it (either superuser or timekpr group)"
                )

        if self._proxy_object is not None and self._user_admin_interface is None:
            try:
                misc.measureDBUSTimeElapsed(pStart=True)
                self._user_admin_interface = self._proxy_object.get_interface(cons.TK_DBUS_USER_ADMIN_INTERFACE)
                misc.measureDBUSTimeElapsed(
                    pStop=True,
                    pPrintToConsole=True,
                    pDbusIFName=cons.TK_DBUS_USER_ADMIN_INTERFACE,
                )
            except Exception as e:
                self._user_admin_interface = None
                log.consoleOut(
                    f"FAILED to connect to timekpr user admin interface: {e}\n"
                    "Please check that timekpr daemon is working and you have "
                    "sufficient permissions to access it (either superuser or timekpr group)"
                )

        if self._proxy_object is not None and self._admin_interface is None:
            try:
                misc.measureDBUSTimeElapsed(pStart=True)
                self._admin_interface = self._proxy_object.get_interface(cons.TK_DBUS_ADMIN_INTERFACE)
                misc.measureDBUSTimeElapsed(
                    pStop=True,
                    pPrintToConsole=True,
                    pDbusIFName=cons.TK_DBUS_ADMIN_INTERFACE,
                )
            except Exception as e:
                self._admin_interface = None
                log.consoleOut(
                    f"FAILED to connect to timekpr admin interface: {e}\n"
                    "Please check that timekpr daemon is working and you have "
                    "sufficient permissions to access it (either superuser or timekpr group)"
                )

        # Retry logic
        if self._user_admin_interface is None or self._admin_interface is None:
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
        is_connected = not (self._user_admin_interface is None or self._admin_interface is None)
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

    # User list and information methods

    def get_user_list(self) -> tuple[int, str, list[str]]:
        """Get list of users."""
        result, message = self._init_return_codes(init_error=True, call_error=False)
        user_list: list[str] = []

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message, user_list = self._user_admin_interface.call_get_user_list_sync()
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.get_user_list.__name__)
                self.init_connection(False, True)

        return result, message, list(user_list)

    def get_user_configuration_and_information(self, username: str, info_level: str) -> tuple[int, str, dict[str, Any]]:
        """Get user configuration and information."""
        result, message = self._init_return_codes(init_error=True, call_error=False)
        user_config: dict[str, Any] = {}

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message, user_config = self._user_admin_interface.call_get_user_information_sync(
                    username, info_level
                )
            except Exception as ex:
                result, message = self._format_exception(
                    str(ex),
                    __name__,
                    self.get_user_configuration_and_information.__name__,
                )
                self.init_connection(False, True)

        return result, message, dict(user_config)

    # User configuration set methods

    def set_allowed_days(self, username: str, day_list: list[str]) -> tuple[int, str]:
        """Set allowed days for a user."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_allowed_days_sync(username, day_list)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_allowed_days.__name__)
                self.init_connection(False, True)

        return result, message

    def set_allowed_hours(
        self,
        username: str,
        day_number: str,
        hour_list: dict[str, dict[str, int]],
    ) -> tuple[int, str]:
        """Set allowed hours for a user on a specific day."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_allowed_hours_sync(
                    username, day_number, hour_list
                )
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_allowed_hours.__name__)
                self.init_connection(False, True)

        return result, message

    def set_time_limit_for_days(self, username: str, day_limits: list[int]) -> tuple[int, str]:
        """Set time limits for each day."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_time_limit_for_days_sync(username, day_limits)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_time_limit_for_days.__name__)
                self.init_connection(False, True)

        return result, message

    def set_time_limit_for_week(self, username: str, time_limit_week: int) -> tuple[int, str]:
        """Set weekly time limit for a user."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_time_limit_for_week_sync(
                    username, time_limit_week
                )
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_time_limit_for_week.__name__)
                self.init_connection(False, True)

        return result, message

    def set_time_limit_for_month(self, username: str, time_limit_month: int) -> tuple[int, str]:
        """Set monthly time limit for a user."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_time_limit_for_month_sync(
                    username, time_limit_month
                )
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_time_limit_for_month.__name__)
                self.init_connection(False, True)

        return result, message

    def set_track_inactive(self, username: str, track_inactive: bool) -> tuple[int, str]:
        """Set whether to track inactive sessions."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_track_inactive_sync(username, track_inactive)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_track_inactive.__name__)
                self.init_connection(False, True)

        return result, message

    def set_hide_tray_icon(self, username: str, hide_tray_icon: bool) -> tuple[int, str]:
        """Set whether to hide the tray icon."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_hide_tray_icon_sync(username, hide_tray_icon)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_hide_tray_icon.__name__)
                self.init_connection(False, True)

        return result, message

    def set_lockout_type(
        self,
        username: str,
        lockout_type: str,
        wake_from: str,
        wake_to: str,
    ) -> tuple[int, str]:
        """Set the lockout type for a user."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_lockout_type_sync(
                    username, lockout_type, wake_from, wake_to
                )
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_lockout_type.__name__)
                self.init_connection(False, True)

        return result, message

    def set_time_left(self, username: str, operation: str, time_left: int) -> tuple[int, str]:
        """Set time left for a user."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_time_left_sync(username, operation, time_left)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_time_left.__name__)
                self.init_connection(False, True)

        return result, message

    # PlayTime configuration methods

    def set_playtime_enabled(self, username: str, enabled: bool) -> tuple[int, str]:
        """Set whether PlayTime is enabled for a user."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_play_time_enabled_sync(username, enabled)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_playtime_enabled.__name__)
                self.init_connection(False, True)

        return result, message

    def set_playtime_limit_override(self, username: str, override: bool) -> tuple[int, str]:
        """Set whether PlayTime limit override is enabled."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_play_time_limit_override_sync(username, override)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_playtime_limit_override.__name__)
                self.init_connection(False, True)

        return result, message

    def set_playtime_unaccounted_intervals_enabled(self, username: str, enabled: bool) -> tuple[int, str]:
        """Set whether PlayTime is allowed during unaccounted intervals."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_play_time_unaccounted_intervals_enabled_sync(
                    username, enabled
                )
            except Exception as ex:
                result, message = self._format_exception(
                    str(ex),
                    __name__,
                    self.set_playtime_unaccounted_intervals_enabled.__name__,
                )
                self.init_connection(False, True)

        return result, message

    def set_playtime_allowed_days(self, username: str, day_list: list[str]) -> tuple[int, str]:
        """Set allowed PlayTime days for a user."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_play_time_allowed_days_sync(username, day_list)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_playtime_allowed_days.__name__)
                self.init_connection(False, True)

        return result, message

    def set_playtime_limits_for_days(self, username: str, limits: list[int]) -> tuple[int, str]:
        """Set PlayTime limits for each day."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_play_time_limits_for_days_sync(username, limits)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_playtime_limits_for_days.__name__)
                self.init_connection(False, True)

        return result, message

    def set_playtime_activities(self, username: str, activities: list[list[str]]) -> tuple[int, str]:
        """Set PlayTime activities for a user."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_play_time_activities_sync(username, activities)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_playtime_activities.__name__)
                self.init_connection(False, True)

        return result, message

    def set_playtime_left(self, username: str, operation: str, time_left: int) -> tuple[int, str]:
        """Set PlayTime left for a user."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._user_admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._user_admin_interface.call_set_play_time_left_sync(
                    username, operation, time_left
                )
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_playtime_left.__name__)
                self.init_connection(False, True)

        return result, message

    # Timekpr configuration methods

    def get_timekpr_configuration(self) -> tuple[int, str, dict[str, Any]]:
        """Get timekpr configuration."""
        result, message = self._init_return_codes(init_error=True, call_error=False)
        config: dict[str, Any] = {}

        if self._admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message, config = self._admin_interface.call_get_timekpr_configuration_sync()
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.get_timekpr_configuration.__name__)
                self.init_connection(False, True)

        return result, message, dict(config)

    def set_timekpr_log_level(self, log_level: int) -> tuple[int, str]:
        """Set the logging level."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._admin_interface.call_set_timekpr_log_level_sync(log_level)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_timekpr_log_level.__name__)
                self.init_connection(False, True)

        return result, message

    def set_timekpr_poll_time(self, poll_time_secs: int) -> tuple[int, str]:
        """Set the poll time."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._admin_interface.call_set_timekpr_poll_time_sync(poll_time_secs)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_timekpr_poll_time.__name__)
                self.init_connection(False, True)

        return result, message

    def set_timekpr_save_time(self, save_time_secs: int) -> tuple[int, str]:
        """Set the save time."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._admin_interface.call_set_timekpr_save_time_sync(save_time_secs)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_timekpr_save_time.__name__)
                self.init_connection(False, True)

        return result, message

    def set_timekpr_track_inactive(self, track_inactive: bool) -> tuple[int, str]:
        """Set default track inactive setting."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._admin_interface.call_set_timekpr_track_inactive_sync(track_inactive)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_timekpr_track_inactive.__name__)
                self.init_connection(False, True)

        return result, message

    def set_timekpr_termination_time(self, termination_time_secs: int) -> tuple[int, str]:
        """Set the termination time."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._admin_interface.call_set_timekpr_termination_time_sync(termination_time_secs)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_timekpr_termination_time.__name__)
                self.init_connection(False, True)

        return result, message

    def set_timekpr_final_warning_time(self, final_warning_time_secs: int) -> tuple[int, str]:
        """Set the final warning time."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._admin_interface.call_set_timekpr_final_warning_time_sync(
                    final_warning_time_secs
                )
            except Exception as ex:
                result, message = self._format_exception(
                    str(ex), __name__, self.set_timekpr_final_warning_time.__name__
                )
                self.init_connection(False, True)

        return result, message

    def set_timekpr_final_notification_time(self, final_notification_time_secs: int) -> tuple[int, str]:
        """Set the final notification time."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._admin_interface.call_set_timekpr_final_notification_time_sync(
                    final_notification_time_secs
                )
            except Exception as ex:
                result, message = self._format_exception(
                    str(ex),
                    __name__,
                    self.set_timekpr_final_notification_time.__name__,
                )
                self.init_connection(False, True)

        return result, message

    def set_timekpr_sessions_ctrl(self, sessions_ctrl: list[str]) -> tuple[int, str]:
        """Set controlled session types."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._admin_interface.call_set_timekpr_sessions_ctrl_sync(sessions_ctrl)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_timekpr_sessions_ctrl.__name__)
                self.init_connection(False, True)

        return result, message

    def set_timekpr_sessions_excl(self, sessions_excl: list[str]) -> tuple[int, str]:
        """Set excluded session types."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._admin_interface.call_set_timekpr_sessions_excl_sync(sessions_excl)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_timekpr_sessions_excl.__name__)
                self.init_connection(False, True)

        return result, message

    def set_timekpr_users_excl(self, users_excl: list[str]) -> tuple[int, str]:
        """Set excluded users."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._admin_interface.call_set_timekpr_users_excl_sync(users_excl)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_timekpr_users_excl.__name__)
                self.init_connection(False, True)

        return result, message

    def set_timekpr_playtime_enabled(self, enabled: bool) -> tuple[int, str]:
        """Set global PlayTime enabled flag."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = self._admin_interface.call_set_timekpr_play_time_enabled_sync(enabled)
            except Exception as ex:
                result, message = self._format_exception(str(ex), __name__, self.set_timekpr_playtime_enabled.__name__)
                self.init_connection(False, True)

        return result, message

    def set_timekpr_playtime_enhanced_activity_monitor_enabled(self, enabled: bool) -> tuple[int, str]:
        """Set enhanced activity monitor enabled flag."""
        result, message = self._init_return_codes(init_error=True, call_error=False)

        if self._admin_interface is not None:
            result, message = self._init_return_codes(init_error=False, call_error=True)
            try:
                result, message = (
                    self._admin_interface.call_set_timekpr_play_time_enhanced_activity_monitor_enabled_sync(enabled)
                )
            except Exception as ex:
                result, message = self._format_exception(
                    str(ex),
                    __name__,
                    self.set_timekpr_playtime_enhanced_activity_monitor_enabled.__name__,
                )
                self.init_connection(False, True)

        return result, message
