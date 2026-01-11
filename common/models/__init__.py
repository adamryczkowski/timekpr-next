"""
Data models for timekpr-next.

This module provides dataclass-based models for structured data,
replacing the nested dictionary approach used in the legacy codebase.

Created as part of Milestone 1 modernization.
"""

from common.models.time_limit import TimeLeft, TimeLimit, TimeSpent
from common.models.user import (
    HourConfig,
    PlayTimeActivity,
    PlayTimeConfig,
    PlayTimeDayLimit,
    UserConfig,
    UserControl,
    UserData,
)

__all__ = [
    "HourConfig",
    "PlayTimeActivity",
    "PlayTimeConfig",
    "PlayTimeDayLimit",
    "TimeLeft",
    "TimeLimit",
    "TimeSpent",
    "UserConfig",
    "UserControl",
    "UserData",
]
