"""
Unit tests for the data models.

Tests dataclass creation, validation, and serialization/deserialization.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from common.models import (
    HourConfig,
    PlayTimeActivity,
    PlayTimeConfig,
    PlayTimeDayLimit,
    TimeLeft,
    TimeLimit,
    TimeSpent,
    UserConfig,
    UserControl,
    UserData,
)


class TestTimeLimit:
    """Tests for TimeLimit dataclass."""

    def test_default_values(self) -> None:
        """Test TimeLimit with default values."""
        limit = TimeLimit()
        assert limit.day == 0
        assert limit.week == 0
        assert limit.month == 0

    def test_custom_values(self) -> None:
        """Test TimeLimit with custom values."""
        limit = TimeLimit(day=3600, week=25200, month=86400)
        assert limit.day == 3600
        assert limit.week == 25200
        assert limit.month == 86400

    def test_negative_day_raises_error(self) -> None:
        """Test that negative day limit raises ValueError."""
        with pytest.raises(ValueError, match="Day limit cannot be negative"):
            TimeLimit(day=-1)

    def test_negative_week_raises_error(self) -> None:
        """Test that negative week limit raises ValueError."""
        with pytest.raises(ValueError, match="Week limit cannot be negative"):
            TimeLimit(week=-1)

    def test_negative_month_raises_error(self) -> None:
        """Test that negative month limit raises ValueError."""
        with pytest.raises(ValueError, match="Month limit cannot be negative"):
            TimeLimit(month=-1)

    def test_to_dict(self) -> None:
        """Test TimeLimit serialization to dictionary."""
        limit = TimeLimit(day=3600, week=25200, month=86400)
        result = limit.to_dict()
        assert result == {"day": 3600, "week": 25200, "month": 86400}

    def test_from_dict(self) -> None:
        """Test TimeLimit deserialization from dictionary."""
        data = {"day": 3600, "week": 25200, "month": 86400}
        limit = TimeLimit.from_dict(data)
        assert limit.day == 3600
        assert limit.week == 25200
        assert limit.month == 86400

    def test_from_dict_with_missing_keys(self) -> None:
        """Test TimeLimit deserialization with missing keys uses defaults."""
        data = {"day": 3600}
        limit = TimeLimit.from_dict(data)
        assert limit.day == 3600
        assert limit.week == 0
        assert limit.month == 0

    def test_roundtrip(self) -> None:
        """Test TimeLimit serialization roundtrip."""
        original = TimeLimit(day=7200, week=50400, month=172800)
        restored = TimeLimit.from_dict(original.to_dict())
        assert original == restored


class TestTimeSpent:
    """Tests for TimeSpent dataclass."""

    def test_default_values(self) -> None:
        """Test TimeSpent with default values."""
        spent = TimeSpent()
        assert spent.day == 0
        assert spent.week == 0
        assert spent.month == 0
        assert spent.balance == 0
        assert spent.session == 0
        assert spent.inactive == 0

    def test_balance_can_be_negative(self) -> None:
        """Test that balance can be negative (borrowed time)."""
        spent = TimeSpent(balance=-3600)
        assert spent.balance == -3600

    def test_negative_day_raises_error(self) -> None:
        """Test that negative day spent raises ValueError."""
        with pytest.raises(ValueError, match="Day spent cannot be negative"):
            TimeSpent(day=-1)

    def test_roundtrip(self) -> None:
        """Test TimeSpent serialization roundtrip."""
        original = TimeSpent(day=1800, week=7200, month=28800, balance=-600, session=900, inactive=300)
        restored = TimeSpent.from_dict(original.to_dict())
        assert original == restored


class TestTimeLeft:
    """Tests for TimeLeft dataclass."""

    def test_default_values(self) -> None:
        """Test TimeLeft with default values."""
        left = TimeLeft()
        assert left.continuous == 0
        assert left.day == 0
        assert left.week == 0
        assert left.month == 0

    def test_roundtrip(self) -> None:
        """Test TimeLeft serialization roundtrip."""
        original = TimeLeft(continuous=3600, day=7200, week=50400, month=172800)
        restored = TimeLeft.from_dict(original.to_dict())
        assert original == restored


class TestHourConfig:
    """Tests for HourConfig dataclass."""

    def test_default_values(self) -> None:
        """Test HourConfig with default values."""
        config = HourConfig()
        assert config.active is False
        assert config.start_minute == 0
        assert config.end_minute == 60
        assert config.unaccounted is False
        assert config.spent == 0
        assert config.inactive == 0

    def test_active_hour(self) -> None:
        """Test HourConfig for an active hour."""
        config = HourConfig(active=True, start_minute=15, end_minute=45)
        assert config.active is True
        assert config.start_minute == 15
        assert config.end_minute == 45

    def test_invalid_start_minute_raises_error(self) -> None:
        """Test that invalid start_minute raises ValueError."""
        with pytest.raises(ValueError, match="start_minute must be 0-59"):
            HourConfig(start_minute=60)

    def test_invalid_end_minute_raises_error(self) -> None:
        """Test that invalid end_minute raises ValueError."""
        with pytest.raises(ValueError, match="end_minute must be 1-60"):
            HourConfig(end_minute=0)

    def test_start_greater_than_end_raises_error(self) -> None:
        """Test that start_minute >= end_minute raises ValueError."""
        with pytest.raises(ValueError, match="start_minute.*must be less than"):
            HourConfig(start_minute=30, end_minute=30)

    def test_roundtrip(self) -> None:
        """Test HourConfig serialization roundtrip."""
        original = HourConfig(active=True, start_minute=10, end_minute=50, unaccounted=True, spent=1800, inactive=300)
        restored = HourConfig.from_dict(original.to_dict())
        assert original == restored


class TestPlayTimeActivity:
    """Tests for PlayTimeActivity dataclass."""

    def test_with_description(self) -> None:
        """Test PlayTimeActivity with description."""
        activity = PlayTimeActivity(process_mask="firefox", description="Firefox browser")
        assert activity.process_mask == "firefox"
        assert activity.description == "Firefox browser"

    def test_without_description(self) -> None:
        """Test PlayTimeActivity without description."""
        activity = PlayTimeActivity(process_mask="steam")
        assert activity.process_mask == "steam"
        assert activity.description is None

    def test_to_config_string_with_description(self) -> None:
        """Test config string format with description."""
        activity = PlayTimeActivity(process_mask="firefox", description="Firefox browser")
        assert activity.to_config_string() == "firefox[Firefox browser]"

    def test_to_config_string_without_description(self) -> None:
        """Test config string format without description."""
        activity = PlayTimeActivity(process_mask="steam")
        assert activity.to_config_string() == "steam"

    def test_roundtrip(self) -> None:
        """Test PlayTimeActivity serialization roundtrip."""
        original = PlayTimeActivity(process_mask="game.exe", description="My Game")
        restored = PlayTimeActivity.from_dict(original.to_dict())
        assert original == restored


class TestPlayTimeDayLimit:
    """Tests for PlayTimeDayLimit dataclass."""

    def test_default_values(self) -> None:
        """Test PlayTimeDayLimit with default values."""
        limit = PlayTimeDayLimit()
        assert limit.limit == 0
        assert limit.left == 0
        assert limit.spent_balance == 0
        assert limit.spent == 0

    def test_roundtrip(self) -> None:
        """Test PlayTimeDayLimit serialization roundtrip."""
        original = PlayTimeDayLimit(limit=3600, left=1800, spent_balance=900, spent=1800)
        restored = PlayTimeDayLimit.from_dict(original.to_dict())
        assert original == restored


class TestPlayTimeConfig:
    """Tests for PlayTimeConfig dataclass."""

    def test_default_values(self) -> None:
        """Test PlayTimeConfig with default values."""
        config = PlayTimeConfig()
        assert config.enabled is False
        assert config.limit_override_enabled is False
        assert config.unaccounted_intervals_enabled is True
        assert config.allowed_weekdays == [1, 2, 3, 4, 5, 6, 7]
        assert config.limits_per_weekday == [0, 0, 0, 0, 0, 0, 0]
        assert config.activities == []
        assert len(config.day_limits) == 7

    def test_with_activities(self) -> None:
        """Test PlayTimeConfig with activities."""
        activities = [
            PlayTimeActivity(process_mask="steam", description="Steam"),
            PlayTimeActivity(process_mask="firefox"),
        ]
        config = PlayTimeConfig(enabled=True, activities=activities)
        assert config.enabled is True
        assert len(config.activities) == 2
        assert config.activities[0].process_mask == "steam"

    def test_roundtrip(self) -> None:
        """Test PlayTimeConfig serialization roundtrip."""
        activities = [PlayTimeActivity(process_mask="game", description="Game")]
        original = PlayTimeConfig(
            enabled=True,
            limit_override_enabled=True,
            unaccounted_intervals_enabled=False,
            allowed_weekdays=[1, 2, 3, 4, 5],
            limits_per_weekday=[3600, 3600, 3600, 3600, 7200],
            activities=activities,
        )
        restored = PlayTimeConfig.from_dict(original.to_dict())
        assert original.enabled == restored.enabled
        assert original.limit_override_enabled == restored.limit_override_enabled
        assert original.allowed_weekdays == restored.allowed_weekdays
        assert len(original.activities) == len(restored.activities)
        assert original.activities[0].process_mask == restored.activities[0].process_mask


class TestUserConfig:
    """Tests for UserConfig dataclass."""

    def test_default_values(self) -> None:
        """Test UserConfig with default values."""
        config = UserConfig(username="testuser")
        assert config.username == "testuser"
        assert config.allowed_weekdays == [1, 2, 3, 4, 5, 6, 7]
        assert config.track_inactive is False
        assert config.hide_tray_icon is False
        assert config.lockout_type == "terminate"
        assert config.wakeup_hour_interval == (0, 23)
        assert len(config.allowed_hours) == 7
        assert len(config.limits_per_weekday) == 7

    def test_allowed_hours_initialized(self) -> None:
        """Test that allowed_hours is properly initialized."""
        config = UserConfig(username="testuser")
        # Check that all days have 24 hours configured
        for day in range(1, 8):
            assert day in config.allowed_hours
            assert len(config.allowed_hours[day]) == 24
            for hour in range(24):
                assert hour in config.allowed_hours[day]
                assert config.allowed_hours[day][hour].active is True

    def test_roundtrip(self) -> None:
        """Test UserConfig serialization roundtrip."""
        original = UserConfig(
            username="testuser",
            allowed_weekdays=[1, 2, 3, 4, 5],
            limits_per_weekday=[7200, 7200, 7200, 7200, 10800, 86400, 86400],
            limit_per_week=50000,
            limit_per_month=200000,
            track_inactive=True,
            hide_tray_icon=True,
            lockout_type="suspend",
            wakeup_hour_interval=(7, 22),
        )
        restored = UserConfig.from_dict(original.to_dict())
        assert original.username == restored.username
        assert original.allowed_weekdays == restored.allowed_weekdays
        assert original.limit_per_week == restored.limit_per_week
        assert original.lockout_type == restored.lockout_type
        assert original.wakeup_hour_interval == restored.wakeup_hour_interval


class TestUserControl:
    """Tests for UserControl dataclass."""

    def test_default_values(self) -> None:
        """Test UserControl with default values."""
        control = UserControl(username="testuser")
        assert control.username == "testuser"
        assert control.playtime_spent_balance == 0
        assert control.playtime_spent_day == 0

    def test_roundtrip(self) -> None:
        """Test UserControl serialization roundtrip."""
        original = UserControl(
            username="testuser",
            time_spent=TimeSpent(day=3600, week=7200),
            playtime_spent_balance=1800,
            playtime_spent_day=900,
        )
        restored = UserControl.from_dict(original.to_dict())
        assert original.username == restored.username
        assert original.time_spent.day == restored.time_spent.day
        assert original.playtime_spent_balance == restored.playtime_spent_balance


class TestUserData:
    """Tests for UserData dataclass."""

    def test_default_values(self) -> None:
        """Test UserData with default values."""
        user = UserData(uid=1000, username="testuser", user_path="/org/freedesktop/login1/user/_1000")
        assert user.uid == 1000
        assert user.username == "testuser"
        assert user.user_path == "/org/freedesktop/login1/user/_1000"
        assert user.is_active is False
        assert user.screensaver_active is False
        assert user.screensaver_key is None
        assert user.config is not None
        assert user.control is not None

    def test_config_initialized_with_username(self) -> None:
        """Test that config is initialized with the correct username."""
        user = UserData(uid=1000, username="testuser", user_path="/path")
        assert user.config.username == "testuser"
        assert user.control.username == "testuser"

    def test_roundtrip(self) -> None:
        """Test UserData serialization roundtrip."""
        original = UserData(
            uid=1000,
            username="testuser",
            user_path="/org/freedesktop/login1/user/_1000",
            time_limit=TimeLimit(day=7200, week=50400),
            time_spent=TimeSpent(day=3600),
            time_left=TimeLeft(continuous=3600, day=3600),
            is_active=True,
            screensaver_active=False,
            screensaver_key="abc123",
        )
        restored = UserData.from_dict(original.to_dict())
        assert original.uid == restored.uid
        assert original.username == restored.username
        assert original.user_path == restored.user_path
        assert original.time_limit.day == restored.time_limit.day
        assert original.time_spent.day == restored.time_spent.day
        assert original.time_left.continuous == restored.time_left.continuous
        assert original.is_active == restored.is_active
        assert original.screensaver_key == restored.screensaver_key
