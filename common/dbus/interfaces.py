"""
Abstract D-Bus interface definitions for timekpr-next.

This module defines abstract base classes for D-Bus client interfaces,
allowing different implementations (dbus-python, dbus-fast) to be used
interchangeably.

Created as part of Milestone 3: D-Bus Modernization.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class TimekprUserClientInterface(ABC):
    """Abstract interface for user-facing D-Bus client operations.

    This interface defines methods for requesting time limits and
    time left information from the timekpr daemon.
    """

    @abstractmethod
    def is_connected(self) -> tuple[bool, bool]:
        """Check if connected to the D-Bus service.

        Returns:
            A tuple of (is_connected, init_completed).
            - is_connected: True if connected to the D-Bus service
            - init_completed: True if initialization completed (even if failed)
        """
        ...

    @abstractmethod
    def init_connection(self, try_once: bool, reschedule: bool = False) -> None:
        """Initialize connection to the timekpr D-Bus service.

        Args:
            try_once: If True, only try once without retrying.
            reschedule: If True, reschedule the connection attempt.
        """
        ...

    @abstractmethod
    def request_time_limits(self, username: str) -> tuple[int, str]:
        """Request time limits for a user.

        Args:
            username: The username to request limits for.

        Returns:
            A tuple of (result_code, message).
            - result_code: 0 on success, negative on error
            - message: Error message if failed, empty on success
        """
        ...

    @abstractmethod
    def request_time_left(self, username: str) -> tuple[int, str]:
        """Request time left for a user.

        Args:
            username: The username to request time left for.

        Returns:
            A tuple of (result_code, message).
            - result_code: 0 on success, negative on error
            - message: Error message if failed, empty on success
        """
        ...

    @abstractmethod
    def process_user_session_attributes(
        self,
        username: str,
        what: str,
        key: str,
        value: str,
    ) -> tuple[int, str]:
        """Process user session attributes.

        Args:
            username: The username to process attributes for.
            what: The operation to perform.
            key: The attribute key.
            value: The attribute value.

        Returns:
            A tuple of (result_code, message).
        """
        ...


class TimekprAdminClientInterface(ABC):
    """Abstract interface for admin D-Bus client operations.

    This interface defines methods for administrative operations
    like getting/setting user configurations and timekpr settings.
    """

    @abstractmethod
    def is_connected(self) -> tuple[bool, bool]:
        """Check if connected to the D-Bus service.

        Returns:
            A tuple of (is_connected, init_completed).
        """
        ...

    @abstractmethod
    def init_connection(self, try_once: bool, reschedule: bool = False) -> None:
        """Initialize connection to the timekpr D-Bus service.

        Args:
            try_once: If True, only try once without retrying.
            reschedule: If True, reschedule the connection attempt.
        """
        ...

    # User list and information methods

    @abstractmethod
    def get_user_list(self) -> tuple[int, str, list[str]]:
        """Get list of users.

        Returns:
            A tuple of (result_code, message, user_list).
        """
        ...

    @abstractmethod
    def get_user_configuration_and_information(
        self,
        username: str,
        info_level: str,
    ) -> tuple[int, str, dict[str, Any]]:
        """Get user configuration and information.

        Args:
            username: The username to get configuration for.
            info_level: The level of information to retrieve.

        Returns:
            A tuple of (result_code, message, user_config).
        """
        ...

    # User configuration set methods

    @abstractmethod
    def set_allowed_days(
        self,
        username: str,
        day_list: list[str],
    ) -> tuple[int, str]:
        """Set allowed days for a user.

        Args:
            username: The username to set days for.
            day_list: List of allowed day numbers as strings.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_allowed_hours(
        self,
        username: str,
        day_number: str,
        hour_list: dict[str, dict[str, int]],
    ) -> tuple[int, str]:
        """Set allowed hours for a user on a specific day.

        Args:
            username: The username to set hours for.
            day_number: The day number to set hours for.
            hour_list: Dictionary of hour configurations.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_time_limit_for_days(
        self,
        username: str,
        day_limits: list[int],
    ) -> tuple[int, str]:
        """Set time limits for each day.

        Args:
            username: The username to set limits for.
            day_limits: List of time limits in seconds for each day.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_time_limit_for_week(
        self,
        username: str,
        time_limit_week: int,
    ) -> tuple[int, str]:
        """Set weekly time limit for a user.

        Args:
            username: The username to set limit for.
            time_limit_week: Weekly time limit in seconds.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_time_limit_for_month(
        self,
        username: str,
        time_limit_month: int,
    ) -> tuple[int, str]:
        """Set monthly time limit for a user.

        Args:
            username: The username to set limit for.
            time_limit_month: Monthly time limit in seconds.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_track_inactive(
        self,
        username: str,
        track_inactive: bool,
    ) -> tuple[int, str]:
        """Set whether to track inactive sessions.

        Args:
            username: The username to set tracking for.
            track_inactive: Whether to track inactive sessions.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_hide_tray_icon(
        self,
        username: str,
        hide_tray_icon: bool,
    ) -> tuple[int, str]:
        """Set whether to hide the tray icon.

        Args:
            username: The username to set icon visibility for.
            hide_tray_icon: Whether to hide the tray icon.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_lockout_type(
        self,
        username: str,
        lockout_type: str,
        wake_from: str,
        wake_to: str,
    ) -> tuple[int, str]:
        """Set the lockout type for a user.

        Args:
            username: The username to set lockout for.
            lockout_type: The type of lockout (lock, suspend, terminate, etc.).
            wake_from: Wake from time for suspendwake mode.
            wake_to: Wake to time for suspendwake mode.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_time_left(
        self,
        username: str,
        operation: str,
        time_left: int,
    ) -> tuple[int, str]:
        """Set time left for a user.

        Args:
            username: The username to set time for.
            operation: The operation (+, -, =).
            time_left: The time value in seconds.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    # PlayTime configuration methods

    @abstractmethod
    def set_playtime_enabled(
        self,
        username: str,
        enabled: bool,
    ) -> tuple[int, str]:
        """Set whether PlayTime is enabled for a user.

        Args:
            username: The username to set PlayTime for.
            enabled: Whether PlayTime is enabled.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_playtime_limit_override(
        self,
        username: str,
        override: bool,
    ) -> tuple[int, str]:
        """Set whether PlayTime limit override is enabled.

        Args:
            username: The username to set override for.
            override: Whether override is enabled.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_playtime_unaccounted_intervals_enabled(
        self,
        username: str,
        enabled: bool,
    ) -> tuple[int, str]:
        """Set whether PlayTime is allowed during unaccounted intervals.

        Args:
            username: The username to set for.
            enabled: Whether allowed during unaccounted intervals.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_playtime_allowed_days(
        self,
        username: str,
        day_list: list[str],
    ) -> tuple[int, str]:
        """Set allowed PlayTime days for a user.

        Args:
            username: The username to set days for.
            day_list: List of allowed day numbers as strings.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_playtime_limits_for_days(
        self,
        username: str,
        limits: list[int],
    ) -> tuple[int, str]:
        """Set PlayTime limits for each day.

        Args:
            username: The username to set limits for.
            limits: List of PlayTime limits in seconds for each day.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_playtime_activities(
        self,
        username: str,
        activities: list[list[str]],
    ) -> tuple[int, str]:
        """Set PlayTime activities for a user.

        Args:
            username: The username to set activities for.
            activities: List of activity definitions.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_playtime_left(
        self,
        username: str,
        operation: str,
        time_left: int,
    ) -> tuple[int, str]:
        """Set PlayTime left for a user.

        Args:
            username: The username to set time for.
            operation: The operation (+, -, =).
            time_left: The time value in seconds.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    # Timekpr configuration methods

    @abstractmethod
    def get_timekpr_configuration(self) -> tuple[int, str, dict[str, Any]]:
        """Get timekpr configuration.

        Returns:
            A tuple of (result_code, message, config).
        """
        ...

    @abstractmethod
    def set_timekpr_log_level(self, log_level: int) -> tuple[int, str]:
        """Set the logging level.

        Args:
            log_level: The log level to set.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_timekpr_poll_time(self, poll_time_secs: int) -> tuple[int, str]:
        """Set the poll time.

        Args:
            poll_time_secs: The poll time in seconds.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_timekpr_save_time(self, save_time_secs: int) -> tuple[int, str]:
        """Set the save time.

        Args:
            save_time_secs: The save time in seconds.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_timekpr_track_inactive(self, track_inactive: bool) -> tuple[int, str]:
        """Set default track inactive setting.

        Args:
            track_inactive: Whether to track inactive by default.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_timekpr_termination_time(
        self,
        termination_time_secs: int,
    ) -> tuple[int, str]:
        """Set the termination time.

        Args:
            termination_time_secs: The termination time in seconds.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_timekpr_final_warning_time(
        self,
        final_warning_time_secs: int,
    ) -> tuple[int, str]:
        """Set the final warning time.

        Args:
            final_warning_time_secs: The final warning time in seconds.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_timekpr_final_notification_time(
        self,
        final_notification_time_secs: int,
    ) -> tuple[int, str]:
        """Set the final notification time.

        Args:
            final_notification_time_secs: The final notification time in seconds.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_timekpr_sessions_ctrl(
        self,
        sessions_ctrl: list[str],
    ) -> tuple[int, str]:
        """Set controlled session types.

        Args:
            sessions_ctrl: List of session types to control.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_timekpr_sessions_excl(
        self,
        sessions_excl: list[str],
    ) -> tuple[int, str]:
        """Set excluded session types.

        Args:
            sessions_excl: List of session types to exclude.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_timekpr_users_excl(
        self,
        users_excl: list[str],
    ) -> tuple[int, str]:
        """Set excluded users.

        Args:
            users_excl: List of usernames to exclude.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_timekpr_playtime_enabled(self, enabled: bool) -> tuple[int, str]:
        """Set global PlayTime enabled flag.

        Args:
            enabled: Whether PlayTime is globally enabled.

        Returns:
            A tuple of (result_code, message).
        """
        ...

    @abstractmethod
    def set_timekpr_playtime_enhanced_activity_monitor_enabled(
        self,
        enabled: bool,
    ) -> tuple[int, str]:
        """Set enhanced activity monitor enabled flag.

        Args:
            enabled: Whether enhanced activity monitor is enabled.

        Returns:
            A tuple of (result_code, message).
        """
        ...


class TimekprDaemonServiceInterface(ABC):
    """Abstract interface for the timekpr daemon D-Bus service.

    This interface defines the server-side D-Bus service that the
    daemon exposes for clients to connect to.
    """

    @abstractmethod
    def start(self) -> None:
        """Start the D-Bus service."""
        ...

    @abstractmethod
    def stop(self) -> None:
        """Stop the D-Bus service."""
        ...

    @abstractmethod
    def export_user_interface(self, username: str, user_path: str) -> None:
        """Export a user-specific interface.

        Args:
            username: The username to export interface for.
            user_path: The D-Bus path for the user interface.
        """
        ...

    @abstractmethod
    def unexport_user_interface(self, username: str) -> None:
        """Unexport a user-specific interface.

        Args:
            username: The username to unexport interface for.
        """
        ...
