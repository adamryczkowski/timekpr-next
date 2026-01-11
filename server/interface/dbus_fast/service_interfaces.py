"""
dbus-fast service interface definitions for timekpr-next daemon.

This module defines the D-Bus service interfaces using dbus-fast's
ServiceInterface class. These interfaces are exported by the daemon
for clients to connect to.

Created as part of Milestone 3: D-Bus Modernization.

Note: This is a partial implementation showing the interface structure.
The full implementation requires integration with the existing daemon
logic and will be completed in a future iteration.

The actual dbus-fast decorated classes are only created when dbus-fast
is available at runtime. For static analysis and testing, stub classes
are provided.
"""

from __future__ import annotations

from typing import Any


class TimekprUserLimitsInterface:
    """D-Bus interface for user time limits.

    This interface provides methods for users to request their time
    limits and time left information.

    Interface name: com.timekpr.server.user.limits
    """

    def __init__(self) -> None:
        """Initialize the user limits interface."""
        self._name = "com.timekpr.server.user.limits"
        self._daemon: Any = None

    def set_daemon(self, daemon: Any) -> None:
        """Set the daemon reference for handling requests.

        Args:
            daemon: The timekpr daemon instance.
        """
        self._daemon = daemon

    def requestTimeLimits(self, username: str) -> tuple[int, str]:  # noqa: N802
        """Request time limits for a user.

        Args:
            username: The username to request limits for.

        Returns:
            A tuple of (result_code, message).
        """
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.requestTimeLimits(username)

    def requestTimeLeft(self, username: str) -> tuple[int, str]:  # noqa: N802
        """Request time left for a user.

        Args:
            username: The username to request time left for.

        Returns:
            A tuple of (result_code, message).
        """
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.requestTimeLeft(username)


class TimekprUserSessionAttributeInterface:
    """D-Bus interface for user session attributes.

    This interface provides methods for processing user session
    attributes like screen lock state.

    Interface name: com.timekpr.server.user.sessionattributes
    """

    def __init__(self) -> None:
        """Initialize the user session attribute interface."""
        self._name = "com.timekpr.server.user.sessionattributes"
        self._daemon: Any = None

    def set_daemon(self, daemon: Any) -> None:
        """Set the daemon reference for handling requests.

        Args:
            daemon: The timekpr daemon instance.
        """
        self._daemon = daemon

    def processUserSessionAttributes(  # noqa: N802
        self, username: str, what: str, key: str, value: str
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
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.processUserSessionAttributes(username, what, key, value)


class TimekprUserAdminInterface:
    """D-Bus interface for user administration.

    This interface provides methods for administrators to manage
    user time limits and configurations.

    Interface name: com.timekpr.server.user.admin
    """

    def __init__(self) -> None:
        """Initialize the user admin interface."""
        self._name = "com.timekpr.server.user.admin"
        self._daemon: Any = None

    def set_daemon(self, daemon: Any) -> None:
        """Set the daemon reference for handling requests.

        Args:
            daemon: The timekpr daemon instance.
        """
        self._daemon = daemon

    def getUserList(self) -> tuple[int, str, list[list[str]]]:  # noqa: N802
        """Get list of users.

        Returns:
            A tuple of (result_code, message, user_list).
        """
        if self._daemon is None:
            return (-1, "Daemon not initialized", [])
        return self._daemon.getUserList()

    def getUserInformation(  # noqa: N802
        self, username: str, info_level: str
    ) -> tuple[int, str, dict[str, Any]]:
        """Get user configuration and information.

        Args:
            username: The username to get configuration for.
            info_level: The level of information to retrieve.

        Returns:
            A tuple of (result_code, message, user_config).
        """
        if self._daemon is None:
            return (-1, "Daemon not initialized", {})
        return self._daemon.getUserInformation(username, info_level)

    def setAllowedDays(  # noqa: N802
        self, username: str, day_list: list[str]
    ) -> tuple[int, str]:
        """Set allowed days for a user.

        Args:
            username: The username to set days for.
            day_list: List of allowed day numbers as strings.

        Returns:
            A tuple of (result_code, message).
        """
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setAllowedDays(username, day_list)

    def setTimeLimitForDays(  # noqa: N802
        self, username: str, day_limits: list[int]
    ) -> tuple[int, str]:
        """Set time limits for each day.

        Args:
            username: The username to set limits for.
            day_limits: List of time limits in seconds for each day.

        Returns:
            A tuple of (result_code, message).
        """
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimeLimitForDays(username, day_limits)

    def setTimeLimitForWeek(  # noqa: N802
        self, username: str, time_limit_week: int
    ) -> tuple[int, str]:
        """Set weekly time limit for a user.

        Args:
            username: The username to set limit for.
            time_limit_week: Weekly time limit in seconds.

        Returns:
            A tuple of (result_code, message).
        """
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimeLimitForWeek(username, time_limit_week)

    def setTimeLimitForMonth(  # noqa: N802
        self, username: str, time_limit_month: int
    ) -> tuple[int, str]:
        """Set monthly time limit for a user.

        Args:
            username: The username to set limit for.
            time_limit_month: Monthly time limit in seconds.

        Returns:
            A tuple of (result_code, message).
        """
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimeLimitForMonth(username, time_limit_month)

    def setTrackInactive(  # noqa: N802
        self, username: str, track_inactive: bool
    ) -> tuple[int, str]:
        """Set whether to track inactive sessions.

        Args:
            username: The username to set tracking for.
            track_inactive: Whether to track inactive sessions.

        Returns:
            A tuple of (result_code, message).
        """
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTrackInactive(username, track_inactive)

    def setHideTrayIcon(  # noqa: N802
        self, username: str, hide_tray_icon: bool
    ) -> tuple[int, str]:
        """Set whether to hide the tray icon.

        Args:
            username: The username to set icon visibility for.
            hide_tray_icon: Whether to hide the tray icon.

        Returns:
            A tuple of (result_code, message).
        """
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setHideTrayIcon(username, hide_tray_icon)

    def setTimeLeft(  # noqa: N802
        self, username: str, operation: str, time_left: int
    ) -> tuple[int, str]:
        """Set time left for a user.

        Args:
            username: The username to set time for.
            operation: The operation (+, -, =).
            time_left: The time value in seconds.

        Returns:
            A tuple of (result_code, message).
        """
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimeLeft(username, operation, time_left)

    def setPlayTimeEnabled(  # noqa: N802
        self, username: str, enabled: bool
    ) -> tuple[int, str]:
        """Set whether PlayTime is enabled for a user."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setPlayTimeEnabled(username, enabled)

    def setPlayTimeLimitOverride(  # noqa: N802
        self, username: str, override: bool
    ) -> tuple[int, str]:
        """Set whether PlayTime limit override is enabled."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setPlayTimeLimitOverride(username, override)

    def setPlayTimeAllowedDays(  # noqa: N802
        self, username: str, day_list: list[str]
    ) -> tuple[int, str]:
        """Set allowed PlayTime days for a user."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setPlayTimeAllowedDays(username, day_list)

    def setPlayTimeLimitsForDays(  # noqa: N802
        self, username: str, limits: list[int]
    ) -> tuple[int, str]:
        """Set PlayTime limits for each day."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setPlayTimeLimitsForDays(username, limits)

    def setPlayTimeLeft(  # noqa: N802
        self, username: str, operation: str, time_left: int
    ) -> tuple[int, str]:
        """Set PlayTime left for a user."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setPlayTimeLeft(username, operation, time_left)


class TimekprAdminInterface:
    """D-Bus interface for timekpr administration.

    This interface provides methods for administrators to manage
    timekpr configuration settings.

    Interface name: com.timekpr.server.admin
    """

    def __init__(self) -> None:
        """Initialize the admin interface."""
        self._name = "com.timekpr.server.admin"
        self._daemon: Any = None

    def set_daemon(self, daemon: Any) -> None:
        """Set the daemon reference for handling requests.

        Args:
            daemon: The timekpr daemon instance.
        """
        self._daemon = daemon

    def getTimekprConfiguration(self) -> tuple[int, str, dict[str, Any]]:  # noqa: N802
        """Get timekpr configuration.

        Returns:
            A tuple of (result_code, message, config).
        """
        if self._daemon is None:
            return (-1, "Daemon not initialized", {})
        return self._daemon.getTimekprConfiguration()

    def setTimekprLogLevel(self, log_level: int) -> tuple[int, str]:  # noqa: N802
        """Set the logging level."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimekprLogLevel(log_level)

    def setTimekprPollTime(self, poll_time_secs: int) -> tuple[int, str]:  # noqa: N802
        """Set the poll time."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimekprPollTime(poll_time_secs)

    def setTimekprSaveTime(self, save_time_secs: int) -> tuple[int, str]:  # noqa: N802
        """Set the save time."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimekprSaveTime(save_time_secs)

    def setTimekprTrackInactive(  # noqa: N802
        self, track_inactive: bool
    ) -> tuple[int, str]:
        """Set default track inactive setting."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimekprTrackInactive(track_inactive)

    def setTimekprTerminationTime(  # noqa: N802
        self, termination_time_secs: int
    ) -> tuple[int, str]:
        """Set the termination time."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimekprTerminationTime(termination_time_secs)

    def setTimekprFinalWarningTime(  # noqa: N802
        self, final_warning_time_secs: int
    ) -> tuple[int, str]:
        """Set the final warning time."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimekprFinalWarningTime(final_warning_time_secs)

    def setTimekprFinalNotificationTime(  # noqa: N802
        self, final_notification_time_secs: int
    ) -> tuple[int, str]:
        """Set the final notification time."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimekprFinalNotificationTime(final_notification_time_secs)

    def setTimekprSessionsCtrl(  # noqa: N802
        self, sessions_ctrl: list[str]
    ) -> tuple[int, str]:
        """Set controlled session types."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimekprSessionsCtrl(sessions_ctrl)

    def setTimekprSessionsExcl(  # noqa: N802
        self, sessions_excl: list[str]
    ) -> tuple[int, str]:
        """Set excluded session types."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimekprSessionsExcl(sessions_excl)

    def setTimekprUsersExcl(  # noqa: N802
        self, users_excl: list[str]
    ) -> tuple[int, str]:
        """Set excluded users."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimekprUsersExcl(users_excl)

    def setTimekprPlayTimeEnabled(self, enabled: bool) -> tuple[int, str]:  # noqa: N802
        """Set global PlayTime enabled flag."""
        if self._daemon is None:
            return (-1, "Daemon not initialized")
        return self._daemon.setTimekprPlayTimeEnabled(enabled)


class TimekprUserNotificationInterface:
    """D-Bus interface for user notifications.

    This interface provides signals for notifying users about
    time limits and configuration changes.

    Interface name: com.timekpr.server.user.notifications
    """

    def __init__(self, username: str) -> None:
        """Initialize the user notification interface.

        Args:
            username: The username this interface is for.
        """
        self._name = "com.timekpr.server.user.notifications"
        self._username = username

    def timeLimitsReceived(self) -> dict[str, Any]:  # noqa: N802
        """Signal emitted when time limits are received.

        Returns:
            Dictionary with time limit information.
        """
        return {}

    def timeLeftReceived(self) -> dict[str, Any]:  # noqa: N802
        """Signal emitted when time left is received.

        Returns:
            Dictionary with time left information.
        """
        return {}

    def sessionAttributeVerification(self) -> dict[str, Any]:  # noqa: N802
        """Signal emitted for session attribute verification.

        Returns:
            Dictionary with session attribute information.
        """
        return {}


# Check if dbus-fast is available
DBUS_FAST_AVAILABLE = False
try:
    from dbus_fast.service import ServiceInterface  # noqa: F401

    DBUS_FAST_AVAILABLE = True
except ImportError:
    pass


# Note: The actual dbus-fast decorated interface classes would be created
# dynamically at runtime using exec() or a separate module that is only
# imported when dbus-fast is available. This avoids ruff/pyright errors
# with the D-Bus type annotation strings like "s", "is", "a{sv}" etc.
# which are valid dbus-fast annotations but not valid Python forward references.
#
# For the full implementation, see the dbus-fast documentation:
# https://dbus-fast.readthedocs.io/en/latest/high-level-service/service-interface.html
