"""
User data models for timekpr-next.

This module provides dataclass-based models for user data,
configuration, and control structures.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from common.models.time_limit import TimeLeft, TimeLimit, TimeSpent


@dataclass
class HourConfig:
    """Configuration for a specific hour.

    Attributes:
        active: Whether the hour is allowed for use.
        start_minute: Start minute within the hour (0-59).
        end_minute: End minute within the hour (1-60).
        unaccounted: Whether time in this hour is not counted against limits.
        spent: Time spent in this hour in seconds.
        inactive: Inactive time in this hour in seconds.
    """

    active: bool = False
    start_minute: int = 0
    end_minute: int = 60
    unaccounted: bool = False
    spent: int = 0
    inactive: int = 0

    def __post_init__(self) -> None:
        """Validate hour configuration after initialization."""
        if not 0 <= self.start_minute <= 59:
            raise ValueError(f"start_minute must be 0-59, got {self.start_minute}")
        if not 1 <= self.end_minute <= 60:
            raise ValueError(f"end_minute must be 1-60, got {self.end_minute}")
        if self.start_minute >= self.end_minute:
            raise ValueError(f"start_minute ({self.start_minute}) must be less than end_minute ({self.end_minute})")

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary representation.

        Returns:
            Dictionary with hour configuration.
        """
        return {
            "active": self.active,
            "start_minute": self.start_minute,
            "end_minute": self.end_minute,
            "unaccounted": self.unaccounted,
            "spent": self.spent,
            "inactive": self.inactive,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "HourConfig":
        """Create HourConfig from dictionary.

        Args:
            data: Dictionary with hour configuration.

        Returns:
            New HourConfig instance.
        """
        return cls(
            active=data.get("active", False),
            start_minute=data.get("start_minute", 0),
            end_minute=data.get("end_minute", 60),
            unaccounted=data.get("unaccounted", False),
            spent=data.get("spent", 0),
            inactive=data.get("inactive", 0),
        )


@dataclass
class PlayTimeActivity:
    """Represents a PlayTime activity (process to monitor).

    Attributes:
        process_mask: Process name or pattern to match.
        description: Human-readable description of the activity.
    """

    process_mask: str
    description: str | None = None

    def to_dict(self) -> dict[str, str | None]:
        """Convert to dictionary representation.

        Returns:
            Dictionary with activity data.
        """
        return {
            "process_mask": self.process_mask,
            "description": self.description,
        }

    @classmethod
    def from_dict(cls, data: dict[str, str | None]) -> "PlayTimeActivity":
        """Create PlayTimeActivity from dictionary.

        Args:
            data: Dictionary with activity data.

        Returns:
            New PlayTimeActivity instance.
        """
        return cls(
            process_mask=data.get("process_mask", ""),
            description=data.get("description"),
        )

    def to_config_string(self) -> str:
        """Convert to configuration file string format.

        Returns:
            String in format "process_mask[description]" or just "process_mask".
        """
        if self.description:
            return f"{self.process_mask}[{self.description}]"
        return self.process_mask


@dataclass
class PlayTimeDayLimit:
    """PlayTime limits and tracking for a specific day.

    Attributes:
        limit: Time limit for PlayTime on this day in seconds.
        left: Time left for PlayTime on this day in seconds.
        spent_balance: Time balance spent for PlayTime.
        spent: Time spent on PlayTime activities.
    """

    limit: int = 0
    left: int = 0
    spent_balance: int = 0
    spent: int = 0

    def to_dict(self) -> dict[str, int]:
        """Convert to dictionary representation.

        Returns:
            Dictionary with PlayTime day limit data.
        """
        return {
            "limit": self.limit,
            "left": self.left,
            "spent_balance": self.spent_balance,
            "spent": self.spent,
        }

    @classmethod
    def from_dict(cls, data: dict[str, int]) -> "PlayTimeDayLimit":
        """Create PlayTimeDayLimit from dictionary.

        Args:
            data: Dictionary with PlayTime day limit data.

        Returns:
            New PlayTimeDayLimit instance.
        """
        return cls(
            limit=data.get("limit", 0),
            left=data.get("left", 0),
            spent_balance=data.get("spent_balance", 0),
            spent=data.get("spent", 0),
        )


@dataclass
class PlayTimeConfig:
    """PlayTime configuration for a user.

    Attributes:
        enabled: Whether PlayTime is enabled for this user.
        limit_override_enabled: Whether PlayTime overrides normal time accounting.
        unaccounted_intervals_enabled: Whether PlayTime is allowed during unaccounted intervals.
        allowed_weekdays: List of weekday numbers (1-7) when PlayTime is allowed.
        limits_per_weekday: List of time limits in seconds for each allowed weekday.
        activities: List of PlayTime activities to monitor.
        day_limits: Dictionary mapping weekday number to PlayTimeDayLimit.
    """

    enabled: bool = False
    limit_override_enabled: bool = False
    unaccounted_intervals_enabled: bool = True
    allowed_weekdays: list[int] = field(default_factory=lambda: [1, 2, 3, 4, 5, 6, 7])
    limits_per_weekday: list[int] = field(default_factory=lambda: [0, 0, 0, 0, 0, 0, 0])
    activities: list[PlayTimeActivity] = field(default_factory=list)
    day_limits: dict[int, PlayTimeDayLimit] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Initialize day limits if not provided."""
        if not self.day_limits:
            for day in range(1, 8):
                self.day_limits[day] = PlayTimeDayLimit()

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary representation.

        Returns:
            Dictionary with PlayTime configuration.
        """
        return {
            "enabled": self.enabled,
            "limit_override_enabled": self.limit_override_enabled,
            "unaccounted_intervals_enabled": self.unaccounted_intervals_enabled,
            "allowed_weekdays": self.allowed_weekdays,
            "limits_per_weekday": self.limits_per_weekday,
            "activities": [a.to_dict() for a in self.activities],
            "day_limits": {k: v.to_dict() for k, v in self.day_limits.items()},
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PlayTimeConfig":
        """Create PlayTimeConfig from dictionary.

        Args:
            data: Dictionary with PlayTime configuration.

        Returns:
            New PlayTimeConfig instance.
        """
        activities = [PlayTimeActivity.from_dict(a) for a in data.get("activities", [])]
        day_limits = {int(k): PlayTimeDayLimit.from_dict(v) for k, v in data.get("day_limits", {}).items()}
        return cls(
            enabled=data.get("enabled", False),
            limit_override_enabled=data.get("limit_override_enabled", False),
            unaccounted_intervals_enabled=data.get("unaccounted_intervals_enabled", True),
            allowed_weekdays=data.get("allowed_weekdays", [1, 2, 3, 4, 5, 6, 7]),
            limits_per_weekday=data.get("limits_per_weekday", [0, 0, 0, 0, 0, 0, 0]),
            activities=activities,
            day_limits=day_limits,
        )


@dataclass
class UserConfig:
    """User configuration for time limits and restrictions.

    Attributes:
        username: The username.
        allowed_weekdays: List of weekday numbers (1-7) when user can use computer.
        allowed_hours: Dictionary mapping weekday to dictionary of hour to HourConfig.
        limits_per_weekday: List of time limits in seconds for each weekday.
        limit_per_week: Weekly time limit in seconds.
        limit_per_month: Monthly time limit in seconds.
        track_inactive: Whether to track inactive sessions.
        hide_tray_icon: Whether to hide the tray icon.
        lockout_type: Type of lockout (lock, suspend, suspendwake, terminate, kill, shutdown).
        wakeup_hour_interval: Tuple of (start_hour, end_hour) for wakeup.
        playtime: PlayTime configuration.
    """

    username: str
    allowed_weekdays: list[int] = field(default_factory=lambda: [1, 2, 3, 4, 5, 6, 7])
    allowed_hours: dict[int, dict[int, HourConfig]] = field(default_factory=dict)
    limits_per_weekday: list[int] = field(default_factory=list)
    limit_per_week: int = 604800  # 7 days in seconds
    limit_per_month: int = 2678400  # 31 days in seconds
    track_inactive: bool = False
    hide_tray_icon: bool = False
    lockout_type: str = "terminate"
    wakeup_hour_interval: tuple[int, int] = (0, 23)
    playtime: PlayTimeConfig = field(default_factory=PlayTimeConfig)

    def __post_init__(self) -> None:
        """Initialize allowed hours if not provided."""
        if not self.allowed_hours:
            for day in range(1, 8):
                self.allowed_hours[day] = {}
                for hour in range(24):
                    self.allowed_hours[day][hour] = HourConfig(active=True)
        if not self.limits_per_weekday:
            self.limits_per_weekday = [86400] * 7  # 24 hours per day

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary representation.

        Returns:
            Dictionary with user configuration.
        """
        allowed_hours_dict = {
            day: {hour: cfg.to_dict() for hour, cfg in hours.items()} for day, hours in self.allowed_hours.items()
        }
        return {
            "username": self.username,
            "allowed_weekdays": self.allowed_weekdays,
            "allowed_hours": allowed_hours_dict,
            "limits_per_weekday": self.limits_per_weekday,
            "limit_per_week": self.limit_per_week,
            "limit_per_month": self.limit_per_month,
            "track_inactive": self.track_inactive,
            "hide_tray_icon": self.hide_tray_icon,
            "lockout_type": self.lockout_type,
            "wakeup_hour_interval": list(self.wakeup_hour_interval),
            "playtime": self.playtime.to_dict(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "UserConfig":
        """Create UserConfig from dictionary.

        Args:
            data: Dictionary with user configuration.

        Returns:
            New UserConfig instance.
        """
        allowed_hours = {}
        for day, hours in data.get("allowed_hours", {}).items():
            allowed_hours[int(day)] = {int(hour): HourConfig.from_dict(cfg) for hour, cfg in hours.items()}

        wakeup = data.get("wakeup_hour_interval", [0, 23])
        wakeup_tuple = (wakeup[0], wakeup[1]) if isinstance(wakeup, list) else wakeup

        playtime_data = data.get("playtime", {})
        playtime = PlayTimeConfig.from_dict(playtime_data) if isinstance(playtime_data, dict) else playtime_data

        return cls(
            username=data.get("username", ""),
            allowed_weekdays=data.get("allowed_weekdays", [1, 2, 3, 4, 5, 6, 7]),
            allowed_hours=allowed_hours,
            limits_per_weekday=data.get("limits_per_weekday", [86400] * 7),
            limit_per_week=data.get("limit_per_week", 604800),
            limit_per_month=data.get("limit_per_month", 2678400),
            track_inactive=data.get("track_inactive", False),
            hide_tray_icon=data.get("hide_tray_icon", False),
            lockout_type=data.get("lockout_type", "terminate"),
            wakeup_hour_interval=wakeup_tuple,
            playtime=playtime,
        )


@dataclass
class UserControl:
    """User time control data (runtime state).

    Attributes:
        username: The username.
        time_spent: Time spent tracking.
        last_checked: Last time the user was checked.
        playtime_spent_balance: PlayTime balance spent.
        playtime_spent_day: PlayTime spent today.
    """

    username: str
    time_spent: TimeSpent = field(default_factory=TimeSpent)
    last_checked: datetime = field(default_factory=datetime.now)
    playtime_spent_balance: int = 0
    playtime_spent_day: int = 0

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary representation.

        Returns:
            Dictionary with user control data.
        """
        return {
            "username": self.username,
            "time_spent": self.time_spent.to_dict(),
            "last_checked": self.last_checked.isoformat(),
            "playtime_spent_balance": self.playtime_spent_balance,
            "playtime_spent_day": self.playtime_spent_day,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "UserControl":
        """Create UserControl from dictionary.

        Args:
            data: Dictionary with user control data.

        Returns:
            New UserControl instance.
        """
        time_spent_data = data.get("time_spent", {})
        time_spent = TimeSpent.from_dict(time_spent_data) if isinstance(time_spent_data, dict) else time_spent_data

        last_checked = data.get("last_checked")
        if isinstance(last_checked, str):
            last_checked = datetime.fromisoformat(last_checked)
        elif last_checked is None:
            last_checked = datetime.now()

        return cls(
            username=data.get("username", ""),
            time_spent=time_spent,
            last_checked=last_checked,
            playtime_spent_balance=data.get("playtime_spent_balance", 0),
            playtime_spent_day=data.get("playtime_spent_day", 0),
        )


@dataclass
class UserData:
    """Complete user data including identity, configuration, and runtime state.

    Attributes:
        uid: User ID.
        username: Username.
        user_path: D-Bus path for the user.
        config: User configuration.
        control: User control/runtime state.
        time_limit: Current time limits.
        time_spent: Current time spent.
        time_left: Current time left.
        is_active: Whether user is currently active.
        screensaver_active: Whether screensaver is running.
        screensaver_key: Verification key for screensaver.
    """

    uid: int
    username: str
    user_path: str
    config: UserConfig | None = None
    control: UserControl | None = None
    time_limit: TimeLimit = field(default_factory=TimeLimit)
    time_spent: TimeSpent = field(default_factory=TimeSpent)
    time_left: TimeLeft = field(default_factory=TimeLeft)
    is_active: bool = False
    screensaver_active: bool = False
    screensaver_key: str | None = None

    def __post_init__(self) -> None:
        """Initialize config and control if not provided."""
        if self.config is None:
            self.config = UserConfig(username=self.username)
        if self.control is None:
            self.control = UserControl(username=self.username)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary representation.

        Returns:
            Dictionary with complete user data.
        """
        return {
            "uid": self.uid,
            "username": self.username,
            "user_path": self.user_path,
            "config": self.config.to_dict() if self.config else None,
            "control": self.control.to_dict() if self.control else None,
            "time_limit": self.time_limit.to_dict(),
            "time_spent": self.time_spent.to_dict(),
            "time_left": self.time_left.to_dict(),
            "is_active": self.is_active,
            "screensaver_active": self.screensaver_active,
            "screensaver_key": self.screensaver_key,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "UserData":
        """Create UserData from dictionary.

        Args:
            data: Dictionary with user data.

        Returns:
            New UserData instance.
        """
        config_data = data.get("config")
        config = UserConfig.from_dict(config_data) if isinstance(config_data, dict) else config_data

        control_data = data.get("control")
        control = UserControl.from_dict(control_data) if isinstance(control_data, dict) else control_data

        time_limit_data = data.get("time_limit", {})
        time_limit = TimeLimit.from_dict(time_limit_data) if isinstance(time_limit_data, dict) else TimeLimit()

        time_spent_data = data.get("time_spent", {})
        time_spent = TimeSpent.from_dict(time_spent_data) if isinstance(time_spent_data, dict) else TimeSpent()

        time_left_data = data.get("time_left", {})
        time_left = TimeLeft.from_dict(time_left_data) if isinstance(time_left_data, dict) else TimeLeft()

        return cls(
            uid=data.get("uid", 0),
            username=data.get("username", ""),
            user_path=data.get("user_path", ""),
            config=config,
            control=control,
            time_limit=time_limit,
            time_spent=time_spent,
            time_left=time_left,
            is_active=data.get("is_active", False),
            screensaver_active=data.get("screensaver_active", False),
            screensaver_key=data.get("screensaver_key"),
        )
