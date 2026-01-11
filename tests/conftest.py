"""Pytest configuration and shared fixtures for timekpr-next tests.

This module provides fixtures that are available to all tests in the suite.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest

from tests.fixtures.dbus_mocks import (
    MockDBusConnection,
    MockDBusInterface,
    create_mock_dbus_module,
)

if TYPE_CHECKING:
    from collections.abc import Generator


@pytest.fixture
def mock_dbus_connection() -> MockDBusConnection:
    """Provide a mock D-Bus connection for testing.

    Returns:
        A MockDBusConnection instance.
    """
    return MockDBusConnection()


@pytest.fixture
def mock_dbus_interface() -> MockDBusInterface:
    """Provide a mock D-Bus interface for testing.

    Returns:
        A MockDBusInterface instance.
    """
    return MockDBusInterface()


@pytest.fixture
def mock_dbus_module() -> MagicMock:
    """Provide a mock dbus module for patching.

    Returns:
        A MagicMock configured to simulate the dbus module.
    """
    return create_mock_dbus_module()


@pytest.fixture
def patched_dbus() -> Generator[MagicMock, None, None]:
    """Patch the dbus module with a mock for the duration of the test.

    Yields:
        The mock dbus module.
    """
    mock_dbus = create_mock_dbus_module()
    with patch.dict("sys.modules", {"dbus": mock_dbus}):
        yield mock_dbus


@pytest.fixture
def temp_config_dir(tmp_path: pytest.TempPathFactory) -> str:
    """Create a temporary configuration directory.

    Args:
        tmp_path: Pytest's temporary path fixture.

    Returns:
        Path to the temporary configuration directory.
    """
    config_dir = tmp_path / "config"  # type: ignore[operator]
    config_dir.mkdir(parents=True, exist_ok=True)
    return str(config_dir)


@pytest.fixture
def temp_work_dir(tmp_path: pytest.TempPathFactory) -> str:
    """Create a temporary work directory.

    Args:
        tmp_path: Pytest's temporary path fixture.

    Returns:
        Path to the temporary work directory.
    """
    work_dir = tmp_path / "work"  # type: ignore[operator]
    work_dir.mkdir(parents=True, exist_ok=True)
    return str(work_dir)
