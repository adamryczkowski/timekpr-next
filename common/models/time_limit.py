"""
Time limit data models for timekpr-next.

This module provides dataclass-based models for time limits,
used throughout the application for tracking and enforcing
time restrictions.
"""

from dataclasses import dataclass


@dataclass
class TimeLimit:
    """Represents time limits for a user.

    Time values are stored in seconds.

    Attributes:
        day: Time limit for the current day in seconds.
        week: Time limit for the current week in seconds.
        month: Time limit for the current month in seconds.
    """

    day: int = 0
    week: int = 0
    month: int = 0

    def __post_init__(self) -> None:
        """Validate time limit values after initialization."""
        if self.day < 0:
            raise ValueError("Day limit cannot be negative")
        if self.week < 0:
            raise ValueError("Week limit cannot be negative")
        if self.month < 0:
            raise ValueError("Month limit cannot be negative")

    def to_dict(self) -> dict[str, int]:
        """Convert to dictionary representation.

        Returns:
            Dictionary with day, week, and month keys.
        """
        return {
            "day": self.day,
            "week": self.week,
            "month": self.month,
        }

    @classmethod
    def from_dict(cls, data: dict[str, int]) -> "TimeLimit":
        """Create TimeLimit from dictionary.

        Args:
            data: Dictionary with day, week, and month keys.

        Returns:
            New TimeLimit instance.
        """
        return cls(
            day=data.get("day", 0),
            week=data.get("week", 0),
            month=data.get("month", 0),
        )


@dataclass
class TimeSpent:
    """Represents time spent by a user.

    Time values are stored in seconds.

    Attributes:
        day: Time spent today in seconds.
        week: Time spent this week in seconds.
        month: Time spent this month in seconds.
        balance: Time balance for the day (can be negative for borrowed time).
        session: Time spent in current session in seconds.
        inactive: Time spent inactive (locked screen, etc.) in seconds.
    """

    day: int = 0
    week: int = 0
    month: int = 0
    balance: int = 0
    session: int = 0
    inactive: int = 0

    def __post_init__(self) -> None:
        """Validate time spent values after initialization."""
        # Note: balance can be negative (borrowed time), but others cannot
        if self.day < 0:
            raise ValueError("Day spent cannot be negative")
        if self.week < 0:
            raise ValueError("Week spent cannot be negative")
        if self.month < 0:
            raise ValueError("Month spent cannot be negative")
        if self.session < 0:
            raise ValueError("Session spent cannot be negative")
        if self.inactive < 0:
            raise ValueError("Inactive time cannot be negative")

    def to_dict(self) -> dict[str, int]:
        """Convert to dictionary representation.

        Returns:
            Dictionary with all time spent values.
        """
        return {
            "day": self.day,
            "week": self.week,
            "month": self.month,
            "balance": self.balance,
            "session": self.session,
            "inactive": self.inactive,
        }

    @classmethod
    def from_dict(cls, data: dict[str, int]) -> "TimeSpent":
        """Create TimeSpent from dictionary.

        Args:
            data: Dictionary with time spent values.

        Returns:
            New TimeSpent instance.
        """
        return cls(
            day=data.get("day", 0),
            week=data.get("week", 0),
            month=data.get("month", 0),
            balance=data.get("balance", 0),
            session=data.get("session", 0),
            inactive=data.get("inactive", 0),
        )


@dataclass
class TimeLeft:
    """Represents time left for a user.

    Time values are stored in seconds.

    Attributes:
        continuous: Continuous time left (considering all limits).
        day: Time left for the current day.
        week: Time left for the current week.
        month: Time left for the current month.
    """

    continuous: int = 0
    day: int = 0
    week: int = 0
    month: int = 0

    def to_dict(self) -> dict[str, int]:
        """Convert to dictionary representation.

        Returns:
            Dictionary with all time left values.
        """
        return {
            "continuous": self.continuous,
            "day": self.day,
            "week": self.week,
            "month": self.month,
        }

    @classmethod
    def from_dict(cls, data: dict[str, int]) -> "TimeLeft":
        """Create TimeLeft from dictionary.

        Args:
            data: Dictionary with time left values.

        Returns:
            New TimeLeft instance.
        """
        return cls(
            continuous=data.get("continuous", 0),
            day=data.get("day", 0),
            week=data.get("week", 0),
            month=data.get("month", 0),
        )
