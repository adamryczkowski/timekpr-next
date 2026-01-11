"""Tests for the constants module.

These tests verify that the constants module is properly structured
and contains the expected values.
"""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


# Mock the dbus module before importing constants
sys.modules["dbus"] = MagicMock()

# Mock the timekpr.common.constants.messages module that constants.py imports
mock_messages = MagicMock()
sys.modules["timekpr"] = MagicMock()
sys.modules["timekpr.common"] = MagicMock()
sys.modules["timekpr.common.constants"] = MagicMock()
sys.modules["timekpr.common.constants.messages"] = mock_messages


class TestVersionConstants:
    """Tests for version-related constants."""

    @pytest.mark.unit
    def test_version_constant_exists(self) -> None:
        """Verify that TK_VERSION constant exists."""
        from common.constants import constants

        assert hasattr(constants, "TK_VERSION")
        assert isinstance(constants.TK_VERSION, str)

    @pytest.mark.unit
    def test_version_format(self) -> None:
        """Verify that TK_VERSION follows semantic versioning format."""
        from common.constants import constants

        version = constants.TK_VERSION
        parts = version.split(".")

        # Should have at least major.minor.patch
        assert len(parts) >= 2, f"Version {version} should have at least major.minor"

        # Each part should be numeric (or numeric with suffix for pre-release)
        for i, part in enumerate(parts[:3]):  # Check first 3 parts
            # Remove any pre-release suffix for checking
            numeric_part = part.split("-")[0].split("+")[0]
            assert numeric_part.isdigit(), f"Version part {i} ({part}) should be numeric"

    @pytest.mark.unit
    def test_dev_active_is_boolean(self) -> None:
        """Verify that TK_DEV_ACTIVE is a boolean."""
        from common.constants import constants

        assert hasattr(constants, "TK_DEV_ACTIVE")
        assert isinstance(constants.TK_DEV_ACTIVE, bool)


class TestLogLevelConstants:
    """Tests for logging-related constants."""

    @pytest.mark.unit
    def test_log_levels_defined(self) -> None:
        """Verify that log level constants are defined."""
        from common.constants import constants

        expected_levels = [
            "TK_LOG_LEVEL_NONE",
            "TK_LOG_LEVEL_INFO",
            "TK_LOG_LEVEL_DEBUG",
            "TK_LOG_LEVEL_EXTRA_DEBUG",
        ]

        for level in expected_levels:
            assert hasattr(constants, level), f"Missing log level constant: {level}"
            assert isinstance(getattr(constants, level), int), f"{level} should be an integer"

    @pytest.mark.unit
    def test_log_levels_ordered(self) -> None:
        """Verify that log levels are properly ordered."""
        from common.constants import constants

        assert constants.TK_LOG_LEVEL_NONE < constants.TK_LOG_LEVEL_INFO
        assert constants.TK_LOG_LEVEL_INFO < constants.TK_LOG_LEVEL_DEBUG
        assert constants.TK_LOG_LEVEL_DEBUG < constants.TK_LOG_LEVEL_EXTRA_DEBUG

    @pytest.mark.unit
    def test_log_owner_constants_defined(self) -> None:
        """Verify that log owner constants are defined."""
        from common.constants import constants

        expected_owners = [
            "TK_LOG_OWNER_SRV",
            "TK_LOG_OWNER_CLIENT",
            "TK_LOG_OWNER_ADMIN",
            "TK_LOG_OWNER_ADMIN_SU",
        ]

        for owner in expected_owners:
            assert hasattr(constants, owner), f"Missing log owner constant: {owner}"
            assert isinstance(getattr(constants, owner), int), f"{owner} should be an integer"


class TestFilePathConstants:
    """Tests for file path constants."""

    @pytest.mark.unit
    def test_directory_constants_are_strings(self) -> None:
        """Verify that directory constants are strings."""
        from common.constants import constants

        directory_constants = [
            "TK_MAIN_CONFIG_DIR",
            "TK_CONFIG_DIR",
            "TK_WORK_DIR",
            "TK_SHARED_DIR",
            "TK_LOGFILE_DIR",
            "TK_LOCALIZATION_DIR",
        ]

        for const in directory_constants:
            assert hasattr(constants, const), f"Missing directory constant: {const}"
            value = getattr(constants, const)
            assert isinstance(value, str), f"{const} should be a string, got {type(value)}"

    @pytest.mark.unit
    def test_dev_directory_constants_exist(self) -> None:
        """Verify that development directory constants exist."""
        from common.constants import constants

        dev_constants = [
            "TK_MAIN_CONFIG_DIR_DEV",
            "TK_CONFIG_DIR_DEV",
            "TK_WORK_DIR_DEV",
            "TK_SHARED_DIR_DEV",
            "TK_LOGFILE_DIR_DEV",
            "TK_LOCALIZATION_DIR_DEV",
        ]

        for const in dev_constants:
            assert hasattr(constants, const), f"Missing dev directory constant: {const}"
            value = getattr(constants, const)
            assert isinstance(value, str), f"{const} should be a string"
