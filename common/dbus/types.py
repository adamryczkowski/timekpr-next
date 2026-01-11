"""
D-Bus type definitions for timekpr-next.

This module defines TypedDict classes for structured D-Bus return types,
providing type safety for D-Bus communication.

Created as part of Milestone 3: D-Bus Modernization.
"""

from __future__ import annotations

from typing import TypedDict


class UserConfigurationDict(TypedDict, total=False):
    """TypedDict for user configuration returned by getUserInformation.

    All fields are optional (total=False) as different info levels
    return different subsets of fields.
    """

    # Basic user info
    USERNAME: str
    USER_ACTIVE: bool

    # Time allowance configuration
    ALLOWED_WEEKDAYS: list[str]
    ALLOWED_HOURS: dict[str, dict[str, dict[str, int]]]
    LIMITS_PER_WEEKDAYS: list[int]
    LIMIT_PER_WEEK: int
    LIMIT_PER_MONTH: int

    # User options
    TRACK_INACTIVE: bool
    HIDE_TRAY_ICON: bool
    LOCKOUT_TYPE: str
    WAKEUP_HOUR_INTERVAL: str

    # Time spent/left (from control file)
    TIME_SPENT_DAY: int
    TIME_SPENT_WEEK: int
    TIME_SPENT_MONTH: int
    TIME_LEFT_DAY: int

    # Actual (real-time) values
    ACTUAL_TIME_SPENT_SESSION: int
    ACTUAL_TIME_INACTIVE_SESSION: int
    ACTUAL_TIME_SPENT_BALANCE: int
    ACTUAL_TIME_SPENT_DAY: int
    ACTUAL_TIME_LEFT_DAY: int
    ACTUAL_TIME_LEFT_CONTINUOUS: int
    ACTUAL_PLAYTIME_LEFT_DAY: int
    ACTUAL_ACTIVE_PLAYTIME_ACTIVITY_COUNT: int

    # PlayTime configuration
    PLAYTIME_ENABLED: bool
    PLAYTIME_LIMIT_OVERRIDE_ENABLED: bool
    PLAYTIME_UNACCOUNTED_INTERVALS_ENABLED: bool
    PLAYTIME_ALLOWED_WEEKDAYS: list[str]
    PLAYTIME_LIMITS_PER_WEEKDAYS: list[int]
    PLAYTIME_ACTIVITIES: list[list[str]]
    PLAYTIME_SPENT_DAY: int
    PLAYTIME_LEFT_DAY: int


class TimekprConfigurationDict(TypedDict, total=False):
    """TypedDict for timekpr configuration returned by getTimekprConfiguration."""

    # Logging
    TIMEKPR_LOGLEVEL: int

    # Time control
    TIMEKPR_POLLTIME: int
    TIMEKPR_SAVE_TIME: int
    TIMEKPR_TERMINATION_TIME: int
    TIMEKPR_FINAL_WARNING_TIME: int
    TIMEKPR_FINAL_NOTIFICATION_TIME: int

    # Session control
    TIMEKPR_TRACK_INACTIVE: bool
    TIMEKPR_SESSION_TYPES_CTRL: list[str]
    TIMEKPR_SESSION_TYPES_EXCL: list[str]
    TIMEKPR_USERS_EXCL: list[str]

    # PlayTime
    TIMEKPR_PLAYTIME_ENABLED: bool
    TIMEKPR_PLAYTIME_ENHANCED_ACTIVITY_MONITOR_ENABLED: bool


class DBusMethodResult(TypedDict):
    """TypedDict for standard D-Bus method result."""

    result: int
    message: str


class DBusMethodResultWithData(TypedDict):
    """TypedDict for D-Bus method result with additional data."""

    result: int
    message: str
    data: dict[str, object]


# D-Bus signature type aliases
# These map Python types to D-Bus type signatures

# Basic types
DBUS_TYPE_BOOLEAN = "b"  # bool
DBUS_TYPE_INT32 = "i"  # int (32-bit signed)
DBUS_TYPE_UINT32 = "u"  # int (32-bit unsigned)
DBUS_TYPE_INT64 = "x"  # int (64-bit signed)
DBUS_TYPE_UINT64 = "t"  # int (64-bit unsigned)
DBUS_TYPE_DOUBLE = "d"  # float
DBUS_TYPE_STRING = "s"  # str
DBUS_TYPE_OBJECT_PATH = "o"  # object path
DBUS_TYPE_SIGNATURE = "g"  # type signature
DBUS_TYPE_VARIANT = "v"  # variant (any type)

# Container types
DBUS_TYPE_ARRAY = "a"  # array prefix
DBUS_TYPE_STRUCT_BEGIN = "("  # struct begin
DBUS_TYPE_STRUCT_END = ")"  # struct end
DBUS_TYPE_DICT_BEGIN = "{"  # dict entry begin
DBUS_TYPE_DICT_END = "}"  # dict entry end

# Common composite signatures used in timekpr
DBUS_SIG_STRING_ARRAY = "as"  # array of strings
DBUS_SIG_INT_ARRAY = "ai"  # array of ints
DBUS_SIG_STRING_VARIANT_DICT = "a{sv}"  # dict of string to variant
DBUS_SIG_STRING_STRING_INT_DICT = "a{sa{si}}"  # dict of string to dict of string to int
DBUS_SIG_STRING_ARRAY_ARRAY = "aas"  # array of array of strings

# Method return signatures used in timekpr
DBUS_SIG_RESULT_MESSAGE = "is"  # (result_code, message)
DBUS_SIG_RESULT_MESSAGE_USERLIST = "isaas"  # (result, message, userlist)
DBUS_SIG_RESULT_MESSAGE_CONFIG = "isa{sv}"  # (result, message, config_dict)
