"""Tests for the logging module.

This module tests both the modern logging API (logger.py) and the
backward-compatible legacy API (log.py).
"""

from __future__ import annotations

import logging
import logging.handlers
import os
import sys
from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import MagicMock

import pytest

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Mock the dbus module before importing
sys.modules["dbus"] = MagicMock()

# Mock the systemd module (may not be available in test environment)
# We need to make the mock return None for JournalHandler to avoid issues
mock_systemd = MagicMock()
mock_journal = MagicMock()
# Make JournalHandler raise ImportError so we don't use the mock handler
mock_journal.JournalHandler = None
del mock_journal.JournalHandler  # This will cause AttributeError when accessed
mock_systemd.journal = mock_journal
sys.modules["systemd"] = mock_systemd
sys.modules["systemd.journal"] = mock_journal

# Mock the timekpr.common.constants.messages module that constants.py imports
mock_messages = MagicMock()
sys.modules["timekpr"] = MagicMock()
sys.modules["timekpr.common"] = MagicMock()
sys.modules["timekpr.common.constants"] = MagicMock()
sys.modules["timekpr.common.constants.messages"] = mock_messages

if TYPE_CHECKING:
    pass


class TestLogLevel:
    """Tests for the LogLevel enum."""

    @pytest.mark.unit
    def test_log_level_values_match_constants(self) -> None:
        """LogLevel enum values should match legacy constants."""
        from common.constants import constants as cons
        from common.log.logger import LogLevel

        assert LogLevel.NONE == cons.TK_LOG_LEVEL_NONE
        assert LogLevel.INFO == cons.TK_LOG_LEVEL_INFO
        assert LogLevel.DEBUG == cons.TK_LOG_LEVEL_DEBUG
        assert LogLevel.EXTRA_DEBUG == cons.TK_LOG_LEVEL_EXTRA_DEBUG

    @pytest.mark.unit
    def test_log_level_ordering(self) -> None:
        """LogLevel values should be ordered correctly."""
        from common.log.logger import LogLevel

        assert LogLevel.NONE < LogLevel.INFO
        assert LogLevel.INFO < LogLevel.DEBUG
        assert LogLevel.DEBUG < LogLevel.EXTRA_DEBUG

    @pytest.mark.unit
    def test_log_level_to_logging_level(self) -> None:
        """LogLevel should convert to Python logging levels correctly."""
        from common.log.logger import LogLevel

        # NONE should map to a level higher than CRITICAL (effectively disabled)
        assert LogLevel.NONE.to_logging_level() > logging.CRITICAL

        # INFO should map to logging.INFO
        assert LogLevel.INFO.to_logging_level() == logging.INFO

        # DEBUG should map to logging.DEBUG
        assert LogLevel.DEBUG.to_logging_level() == logging.DEBUG

        # EXTRA_DEBUG should be lower (more verbose) than DEBUG
        assert LogLevel.EXTRA_DEBUG.to_logging_level() < logging.DEBUG

    @pytest.mark.unit
    def test_log_level_from_int(self) -> None:
        """LogLevel.from_int should convert integers correctly."""
        from common.log.logger import LogLevel

        assert LogLevel.from_int(0) == LogLevel.NONE
        assert LogLevel.from_int(1) == LogLevel.INFO
        assert LogLevel.from_int(2) == LogLevel.DEBUG
        assert LogLevel.from_int(3) == LogLevel.EXTRA_DEBUG

        # Invalid values should default to INFO
        assert LogLevel.from_int(99) == LogLevel.INFO
        assert LogLevel.from_int(-1) == LogLevel.INFO


class TestLogOwner:
    """Tests for the LogOwner enum."""

    @pytest.mark.unit
    def test_log_owner_values_match_constants(self) -> None:
        """LogOwner enum values should match legacy constants."""
        from common.constants import constants as cons
        from common.log.logger import LogOwner

        assert LogOwner.SERVER == cons.TK_LOG_OWNER_SRV
        assert LogOwner.CLIENT == cons.TK_LOG_OWNER_CLIENT
        assert LogOwner.ADMIN == cons.TK_LOG_OWNER_ADMIN
        assert LogOwner.ADMIN_SU == cons.TK_LOG_OWNER_ADMIN_SU


class TestSetupLogging:
    """Tests for the setup_logging function."""

    @pytest.mark.unit
    def test_setup_logging_returns_logger(self) -> None:
        """setup_logging should return a Logger instance."""
        from common.log.logger import setup_logging

        logger = setup_logging(name="test_timekpr", use_journal=False, use_file=False)
        assert isinstance(logger, logging.Logger)
        assert logger.name == "test_timekpr"

    @pytest.mark.unit
    def test_setup_logging_sets_level(self) -> None:
        """setup_logging should set the correct log level."""
        from common.log.logger import LogLevel, setup_logging

        logger = setup_logging(
            name="test_level",
            level=LogLevel.DEBUG,
            use_journal=False,
            use_file=False,
        )
        assert logger.level == logging.DEBUG

    @pytest.mark.unit
    def test_setup_logging_with_integer_level(self) -> None:
        """setup_logging should accept integer log levels."""
        from common.constants import constants as cons
        from common.log.logger import setup_logging

        logger = setup_logging(
            name="test_int_level",
            level=cons.TK_LOG_LEVEL_DEBUG,
            use_journal=False,
            use_file=False,
        )
        assert logger.level == logging.DEBUG

    @pytest.mark.unit
    def test_setup_logging_creates_file_handler(self, tmp_path: Path) -> None:
        """setup_logging should create a file handler when log_dir is specified."""
        from common.constants import constants as cons
        from common.log.logger import LogOwner, setup_logging

        log_dir = str(tmp_path)
        logger = setup_logging(
            name="test_file",
            log_dir=log_dir,
            owner=LogOwner.SERVER,
            username="",
            use_journal=False,
            use_console=False,
            use_file=True,
        )

        # Check that a FileHandler was added
        file_handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
        assert len(file_handlers) == 1

        # Check that the log file was created
        log_file = os.path.join(log_dir, cons.TK_LOG_FILE)
        assert os.path.exists(log_file)

    @pytest.mark.unit
    def test_setup_logging_creates_console_handler(self) -> None:
        """setup_logging should create a console handler when use_console=True."""
        from common.log.logger import setup_logging

        logger = setup_logging(
            name="test_console",
            use_journal=False,
            use_console=True,
            use_file=False,
        )

        # Check that a StreamHandler was added
        stream_handlers = [h for h in logger.handlers if isinstance(h, logging.StreamHandler)]
        assert len(stream_handlers) >= 1

    @pytest.mark.unit
    def test_setup_logging_clears_existing_handlers(self) -> None:
        """setup_logging should clear existing handlers to avoid duplicates."""
        from common.log.logger import setup_logging

        # Setup logging twice
        logger1 = setup_logging(name="test_clear", use_journal=False, use_console=True, use_file=False)
        initial_count = len(logger1.handlers)

        logger2 = setup_logging(name="test_clear", use_journal=False, use_console=True, use_file=False)

        # Should have the same number of handlers, not double
        assert len(logger2.handlers) == initial_count


class TestGetLogger:
    """Tests for the get_logger function."""

    @pytest.mark.unit
    def test_get_logger_returns_logger(self) -> None:
        """get_logger should return a Logger instance."""
        from common.log.logger import get_logger

        logger = get_logger("test.module")
        assert isinstance(logger, logging.Logger)

    @pytest.mark.unit
    def test_get_logger_with_none_returns_root(self) -> None:
        """get_logger(None) should return the root timekpr logger."""
        from common.log.logger import get_logger, setup_logging

        setup_logging(name="timekpr", use_journal=False, use_file=False)
        logger = get_logger(None)
        assert logger.name == "timekpr"

    @pytest.mark.unit
    def test_get_logger_creates_child_logger(self) -> None:
        """get_logger should create child loggers under timekpr namespace."""
        from common.log.logger import get_logger, setup_logging

        setup_logging(name="timekpr", use_journal=False, use_file=False)
        logger = get_logger("mymodule")
        assert logger.name == "timekpr.mymodule"

    @pytest.mark.unit
    def test_get_logger_preserves_timekpr_prefix(self) -> None:
        """get_logger should preserve names that already start with 'timekpr.'."""
        from common.log.logger import get_logger

        logger = get_logger("timekpr.common.log")
        assert logger.name == "timekpr.common.log"


class TestLogLevelFunctions:
    """Tests for log level getter/setter functions."""

    @pytest.mark.unit
    def test_get_log_level(self) -> None:
        """get_log_level should return the current log level."""
        from common.log.logger import LogLevel, get_log_level, setup_logging

        setup_logging(name="test_get_level", level=LogLevel.DEBUG, use_journal=False, use_file=False)
        assert get_log_level() == LogLevel.DEBUG

    @pytest.mark.unit
    def test_set_log_level(self) -> None:
        """set_log_level should change the log level."""
        from common.log.logger import LogLevel, get_log_level, set_log_level, setup_logging

        setup_logging(name="test_set_level", level=LogLevel.INFO, use_journal=False, use_file=False)
        set_log_level(LogLevel.DEBUG)
        assert get_log_level() == LogLevel.DEBUG

    @pytest.mark.unit
    def test_set_log_level_with_integer(self) -> None:
        """set_log_level should accept integer values."""
        from common.constants import constants as cons
        from common.log.logger import LogLevel, get_log_level, set_log_level, setup_logging

        setup_logging(name="test_set_int", level=LogLevel.INFO, use_journal=False, use_file=False)
        set_log_level(cons.TK_LOG_LEVEL_EXTRA_DEBUG)
        assert get_log_level() == LogLevel.EXTRA_DEBUG


class TestIsDebugEnabled:
    """Tests for the is_debug_enabled function."""

    @pytest.mark.unit
    def test_is_debug_enabled_at_debug_level(self) -> None:
        """is_debug_enabled should return True when at DEBUG level."""
        from common.log.logger import LogLevel, is_debug_enabled, setup_logging

        setup_logging(name="test_debug_enabled", level=LogLevel.DEBUG, use_journal=False, use_file=False)
        assert is_debug_enabled(LogLevel.DEBUG) is True
        assert is_debug_enabled(LogLevel.INFO) is True

    @pytest.mark.unit
    def test_is_debug_enabled_at_info_level(self) -> None:
        """is_debug_enabled should return False for DEBUG when at INFO level."""
        from common.log.logger import LogLevel, is_debug_enabled, setup_logging

        setup_logging(name="test_debug_disabled", level=LogLevel.INFO, use_journal=False, use_file=False)
        assert is_debug_enabled(LogLevel.DEBUG) is False
        assert is_debug_enabled(LogLevel.INFO) is True

    @pytest.mark.unit
    def test_is_debug_enabled_with_integer(self) -> None:
        """is_debug_enabled should accept integer values."""
        from common.constants import constants as cons
        from common.log.logger import LogLevel, is_debug_enabled, setup_logging

        setup_logging(name="test_debug_int", level=LogLevel.DEBUG, use_journal=False, use_file=False)
        assert is_debug_enabled(cons.TK_LOG_LEVEL_DEBUG) is True


class TestFlushHandlers:
    """Tests for the flush_handlers function."""

    @pytest.mark.unit
    def test_flush_handlers_does_not_raise(self) -> None:
        """flush_handlers should not raise exceptions."""
        from common.log.logger import flush_handlers, setup_logging

        setup_logging(name="test_flush", use_journal=False, use_file=False)
        # Should not raise
        flush_handlers()


class TestLegacyAPI:
    """Tests for the backward-compatible legacy API in log.py."""

    @pytest.mark.unit
    def test_legacy_set_logging(self, tmp_path: Path) -> None:
        """Legacy setLogging should work correctly."""
        from common.constants import constants as cons
        from common.log import log

        log_dir = str(tmp_path)
        log.setLogging(
            cons.TK_LOG_LEVEL_INFO,
            log_dir,
            cons.TK_LOG_OWNER_SRV,
            "",
        )

        # Should be able to log without errors
        log.log(cons.TK_LOG_LEVEL_INFO, "Test message")

    @pytest.mark.unit
    def test_legacy_is_logging_active(self) -> None:
        """Legacy isLoggingActive should return True after setup."""
        from common.log import log
        from common.log.logger import setup_logging

        setup_logging(name="timekpr", use_journal=False, use_file=False)
        assert log.isLoggingActive() is True

    @pytest.mark.unit
    def test_legacy_is_debug_enabled(self) -> None:
        """Legacy isDebugEnabled should work correctly."""
        from common.constants import constants as cons
        from common.log import log
        from common.log.logger import LogLevel, setup_logging

        setup_logging(name="timekpr", level=LogLevel.DEBUG, use_journal=False, use_file=False)
        assert log.isDebugEnabled(cons.TK_LOG_LEVEL_DEBUG) is True
        assert log.isDebugEnabled(cons.TK_LOG_LEVEL_INFO) is True

    @pytest.mark.unit
    def test_legacy_get_log_level(self) -> None:
        """Legacy getLogLevel should return integer level."""
        from common.constants import constants as cons
        from common.log import log
        from common.log.logger import LogLevel, setup_logging

        setup_logging(name="timekpr", level=LogLevel.DEBUG, use_journal=False, use_file=False)
        assert log.getLogLevel() == cons.TK_LOG_LEVEL_DEBUG

    @pytest.mark.unit
    def test_legacy_set_log_level(self) -> None:
        """Legacy setLogLevel should change the level."""
        from common.constants import constants as cons
        from common.log import log
        from common.log.logger import LogLevel, setup_logging

        setup_logging(name="timekpr", level=LogLevel.INFO, use_journal=False, use_file=False)
        log.setLogLevel(cons.TK_LOG_LEVEL_DEBUG)
        assert log.getLogLevel() == cons.TK_LOG_LEVEL_DEBUG

    @pytest.mark.unit
    def test_legacy_log_function(self) -> None:
        """Legacy log function should log messages."""
        from common.constants import constants as cons
        from common.log import log
        from common.log.logger import LogLevel, get_logger, setup_logging

        setup_logging(name="timekpr", level=LogLevel.DEBUG, use_journal=False, use_file=False)

        # Add a handler to capture log output
        logger = get_logger("timekpr")
        handler = logging.handlers.MemoryHandler(capacity=100)
        logger.addHandler(handler)

        log.log(cons.TK_LOG_LEVEL_INFO, "Test info message")
        log.log(cons.TK_LOG_LEVEL_DEBUG, "Test debug message")

        # Flush and check
        handler.flush()
        assert len(handler.buffer) >= 2

        # Clean up
        logger.removeHandler(handler)

    @pytest.mark.unit
    def test_legacy_flush_log_file(self) -> None:
        """Legacy flushLogFile should not raise."""
        from common.log import log
        from common.log.logger import setup_logging

        setup_logging(name="timekpr", use_journal=False, use_file=False)
        # Should not raise
        log.flushLogFile()

    @pytest.mark.unit
    def test_legacy_auto_flush_log_file(self) -> None:
        """Legacy autoFlushLogFile should not raise."""
        from common.log import log
        from common.log.logger import setup_logging

        setup_logging(name="timekpr", use_journal=False, use_file=False)
        # Should not raise
        log.autoFlushLogFile()

    @pytest.mark.unit
    def test_legacy_console_out(self, capsys: pytest.CaptureFixture[str]) -> None:
        """Legacy consoleOut should print to stdout."""
        from common.log import log

        log.consoleOut("Test", "output")
        captured = capsys.readouterr()
        assert "Test output" in captured.out


class TestFileLogging:
    """Tests for file-based logging."""

    @pytest.mark.unit
    def test_log_file_creation_for_client(self, tmp_path: Path) -> None:
        """Log file should be created with correct name for client."""
        from common.constants import constants as cons
        from common.log.logger import LogOwner, setup_logging

        log_dir = str(tmp_path)
        username = "testuser"

        setup_logging(
            name="test_client_file",
            log_dir=log_dir,
            owner=LogOwner.CLIENT,
            username=username,
            use_journal=False,
            use_console=False,
            use_file=True,
        )

        expected_file = cons.TK_LOG_FILE_CLIENT.replace(cons.TK_LOG_USER, username)
        log_file = os.path.join(log_dir, expected_file)
        assert os.path.exists(log_file)

    @pytest.mark.unit
    def test_log_file_creation_for_admin(self, tmp_path: Path) -> None:
        """Log file should be created with correct name for admin."""
        from common.constants import constants as cons
        from common.log.logger import LogOwner, setup_logging

        log_dir = str(tmp_path)
        username = "adminuser"

        setup_logging(
            name="test_admin_file",
            log_dir=log_dir,
            owner=LogOwner.ADMIN,
            username=username,
            use_journal=False,
            use_console=False,
            use_file=True,
        )

        expected_file = cons.TK_LOG_FILE_ADMIN.replace(cons.TK_LOG_USER, username)
        log_file = os.path.join(log_dir, expected_file)
        assert os.path.exists(log_file)

    @pytest.mark.unit
    def test_log_message_written_to_file(self, tmp_path: Path) -> None:
        """Log messages should be written to the log file."""
        from common.constants import constants as cons
        from common.log.logger import LogLevel, LogOwner, setup_logging

        log_dir = str(tmp_path)

        # setup_logging returns the logger with the file handler attached
        logger = setup_logging(
            name="test_write_file_msg",
            level=LogLevel.INFO,
            log_dir=log_dir,
            owner=LogOwner.SERVER,
            username="",
            use_journal=False,
            use_console=False,
            use_file=True,
        )

        test_message = "This is a test log message"
        logger.info(test_message)

        # Flush all handlers on this logger
        for handler in logger.handlers:
            handler.flush()

        log_file = os.path.join(log_dir, cons.TK_LOG_FILE)
        with open(log_file) as f:
            content = f.read()
            assert test_message in content
