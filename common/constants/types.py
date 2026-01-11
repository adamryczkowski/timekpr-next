"""
Type definitions for timekpr-next constants.

This module provides TypedDict definitions for D-Bus return types
and other structured data used throughout the application.

Created as part of Milestone 1 modernization.
"""

from typing import Any, TypedDict


class NotificationConfigDict(TypedDict):
    """Configuration for a notification priority level."""

    NOTIF_ICON: str  # Notification icon name
    STATUS_ICON: str  # Status/tray icon filename
    DBUS_PRIO: Any  # D-Bus priority (dbus.Byte)


class HourConfigDict(TypedDict):
    """Configuration for an hour's time limits."""

    STARTMIN: int  # Start minute (0-59)
    ENDMIN: int  # End minute (1-60)
    UACC: bool  # Whether hour is unaccounted


class DayConfigDict(TypedDict):
    """Configuration for a day's time limits."""

    NEXTDAY: str  # Next day index
    PREVDAY: str  # Previous day index
    LIMITD: int | None  # Day limit in seconds
    SPENTBD: int | None  # Time balance spent
    LEFTD: int | None  # Time left for day


class UserLimitsDict(TypedDict, total=False):
    """User time limits structure."""

    LIMITW: int | None  # Week limit
    LIMITM: int | None  # Month limit
    LEFT: int  # Continuous time left
    LEFTW: int  # Week time left
    LEFTM: int  # Month time left
    SPENTD: int  # Day spent
    SPENTW: int  # Week spent
    SPENTM: int  # Month spent
    SPENT: int  # Session spent
    SLEEP: int  # Inactive time


class PlayTimeDayDict(TypedDict):
    """PlayTime configuration for a specific day."""

    LIMITD: int  # Day limit
    LEFTD: int  # Time left
    SPENTBD: int  # Balance spent
    SPENTD: int  # Day spent


class PlayTimeCountersDict(TypedDict, total=False):
    """PlayTime counters structure."""

    PTLSTC: int  # Process list count


class DBusUserInfoResult(TypedDict):
    """Result from D-Bus getUserInformation call."""

    success: bool
    message: str
    data: dict[str, Any] | None


class DBusOperationResult(TypedDict):
    """Result from D-Bus operation calls."""

    success: bool
    message: str


class SessionPropertiesDict(TypedDict, total=False):
    """D-Bus session properties."""

    SESSION_OBJECT: str
    SESSION_INTERFACE: str
    SESSION_PROPERTIES_INTERFACE: str
    SESSION_STATIC_PROPERTIES: dict[str, Any]
