"""
Logging module for timekpr-next.

This module provides logging functionality for the application,
supporting both file and console output.

Created on Aug 28, 2018
@author: mjasnik

Type hints added as part of Milestone 1 modernization.
"""

from __future__ import annotations

import os
from datetime import datetime
from typing import Any

# timekpr imports
from timekpr.common.constants import constants as cons

# Module-level state variables
_LOG_LEVEL: int = cons.TK_LOG_LEVEL_INFO
_LOG_FILE: str | None = None
_LOG_PEND_EVT_CNT: int = 0
_LOG_PEND_FLUSH_CNT: int = 0
_LOG_BUFFER: list[str] = []


def _getLogFileName(pWho: int, pUserName: str) -> str:
    """Get the log file name based on the log owner type.

    Args:
        pWho: The log owner type (TK_LOG_OWNER_SRV, TK_LOG_OWNER_CLIENT, etc.).
        pUserName: The username to include in the log file name.

    Returns:
        The log file name with the username substituted.
    """
    if pWho == cons.TK_LOG_OWNER_CLIENT:
        logFile = cons.TK_LOG_FILE_CLIENT
    elif pWho == cons.TK_LOG_OWNER_ADMIN:
        logFile = cons.TK_LOG_FILE_ADMIN
    elif pWho == cons.TK_LOG_OWNER_ADMIN_SU:
        logFile = cons.TK_LOG_FILE_ADMIN_SU
    else:
        logFile = cons.TK_LOG_FILE

    return logFile.replace(cons.TK_LOG_USER, pUserName, 1)


def _output(pText: str) -> None:
    """Print to console and/or buffer for file output.

    Args:
        pText: The text to output.
    """
    global _LOG_FILE, _LOG_PEND_EVT_CNT, _LOG_BUFFER

    # format text with timestamp
    logText = f"{datetime.now().strftime(cons.TK_LOG_DATETIME_FORMAT)}: {pText}"
    # prepare a line for file
    _LOG_BUFFER.append(f"{logText}\n")

    # in development mode, we spit out in console as well
    if cons.TK_DEV_ACTIVE:
        print(logText)

    # log only if enough calls are passed to log
    if _LOG_PEND_EVT_CNT >= cons.TK_LOG_AUTO_FLUSH_EVT_CNT:
        # write buffers to log file
        flushLogFile()


def setLogging(pLogLevel: int, pLogDir: str, pWho: int, pUserName: str) -> None:
    """Set up logging configuration.

    Args:
        pLogLevel: The log level (TK_LOG_LEVEL_NONE, TK_LOG_LEVEL_INFO, etc.).
        pLogDir: The directory where log files will be stored.
        pWho: The log owner type.
        pUserName: The username for the log file.
    """
    global _LOG_FILE
    # set up level
    setLogLevel(pLogLevel)
    # set up file
    _LOG_FILE = os.path.join(pLogDir, _getLogFileName(pWho, pUserName))


def isLoggingActive() -> bool:
    """Check if logging is active (log file is configured).

    Returns:
        True if logging is active, False otherwise.
    """
    global _LOG_FILE
    return _LOG_FILE is not None


def isDebugEnabled(pDebugLevel: int = cons.TK_LOG_LEVEL_DEBUG) -> bool:
    """Check if debug logging is enabled at the specified level.

    Args:
        pDebugLevel: The debug level to check against.

    Returns:
        True if the current log level allows the specified debug level.
    """
    global _LOG_LEVEL
    return pDebugLevel <= _LOG_LEVEL


def getLogLevel() -> int:
    """Get the current log level.

    Returns:
        The current log level.
    """
    global _LOG_LEVEL
    return _LOG_LEVEL


def setLogLevel(pLvl: int) -> None:
    """Set the log level.

    Args:
        pLvl: The new log level.
    """
    global _LOG_LEVEL
    _LOG_LEVEL = pLvl


def log(pLvl: int, pText: str) -> None:
    """Log a message at the specified level.

    Args:
        pLvl: The log level for this message.
        pText: The message to log.
    """
    global _LOG_LEVEL, _LOG_PEND_EVT_CNT
    # check debug level and output
    if pLvl <= _LOG_LEVEL:
        # add to pending event cnt
        _LOG_PEND_EVT_CNT += 1
        # redirect to output
        _output(pText)


def autoFlushLogFile() -> None:
    """Automatically flush the log file based on poll time.

    This should be called periodically to ensure logs are written.
    """
    global _LOG_PEND_FLUSH_CNT
    _LOG_PEND_FLUSH_CNT += 1

    # when the time has come, just flush the log file
    if _LOG_PEND_FLUSH_CNT >= cons.TK_POLLTIME:
        flushLogFile()


def flushLogFile() -> None:
    """Flush the log buffer to the log file."""
    global _LOG_FILE, _LOG_BUFFER, _LOG_PEND_EVT_CNT, _LOG_PEND_FLUSH_CNT

    # we can only flush if there is a file and buffer has content
    if _LOG_FILE is not None and len(_LOG_BUFFER) > 0:
        try:
            with open(_LOG_FILE, "a") as logFile:
                logFile.writelines(_LOG_BUFFER)
                _LOG_PEND_EVT_CNT = 0
                _LOG_PEND_FLUSH_CNT = 0
                _LOG_BUFFER.clear()
        except Exception as ex:
            consoleOut(f"ERROR, CAN NOT WRITE TO LOG DUE TO:\n{ex}")


def consoleOut(*args: Any) -> None:
    """Print everything passed to console.

    Args:
        *args: Arguments to print.
    """
    print(*args)
