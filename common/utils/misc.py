"""
Miscellaneous utility functions for timekpr-next.

This module provides various utility functions used throughout
the application, including time measurement, user name handling,
and process management.

Created on Aug 28, 2018
@author: mjasnik

Type hints added as part of Milestone 1 modernization.
"""

from __future__ import annotations

import inspect
import os
import pwd
import stat
from datetime import datetime
from typing import TYPE_CHECKING, Any

try:
    import psutil

    _PSUTIL: bool = True
except (ImportError, ValueError):
    _PSUTIL = False

# timekpr imports
from timekpr.common.constants import constants as cons
from timekpr.common.log import log

if TYPE_CHECKING:
    from pwd import struct_passwd

# Module-level state for time measurement
_START_TIME: datetime | None = None
_END_TIME: datetime | None = None
_RESULT: float = 0.0


def whoami() -> str:
    """Return caller's name from the call stack.

    Returns:
        The name of the calling function.
    """
    return inspect.stack()[1][3]


def getNormalizedUserNames(
    pUID: int | None = None,
    pUser: struct_passwd | None = None,
) -> tuple[str | None, str]:
    """Get usernames and/or normalize them.

    Args:
        pUID: User ID to look up.
        pUser: Pre-fetched passwd struct.

    Returns:
        Tuple of (username, full_name). Full name is empty string if same as username.
    """
    user = pUser
    userName: str | None = None
    userNameFull: str = ""

    try:
        if pUID is not None:
            user = pwd.getpwuid(pUID)
        if user is not None:
            userName = user.pw_name
            userNameFull = user.pw_gecos
        # workaround for distros that have one or more "," at the end of user full name
        userNameFull = userNameFull.rstrip(",")
        # if username is exactly the same as full name, no need to show it separately
        userNameFull = userNameFull if userNameFull != userName else ""
    except KeyError:
        pass

    return userName, userNameFull


def measureTimeElapsed(
    pStart: bool = False,
    pStop: bool = False,
    pResult: bool = False,
) -> float:
    """Calculate the time difference in the simplest manner.

    Args:
        pStart: If True, start the timer.
        pStop: If True, stop the timer and calculate elapsed time.
        pResult: Unused, kept for backward compatibility.

    Returns:
        The elapsed time in seconds.
    """
    global _START_TIME, _END_TIME, _RESULT

    if pStart:
        _START_TIME = datetime.now()
    if pStop:
        _END_TIME = datetime.now()
        if _START_TIME is not None:
            _RESULT = (_END_TIME - _START_TIME).total_seconds()
        _START_TIME = _END_TIME

    return _RESULT


def measureDBUSTimeElapsed(
    pStart: bool = False,
    pStop: bool = False,
    pPrintToConsole: bool = False,
    pDbusIFName: str = "",
) -> float:
    """Calculate D-Bus call time and log if too slow.

    Args:
        pStart: If True, start the timer.
        pStop: If True, stop the timer and check performance.
        pPrintToConsole: If True, print to console instead of log file.
        pDbusIFName: The D-Bus interface name for logging.

    Returns:
        The elapsed time in seconds.
    """
    result = measureTimeElapsed(pStart, pStop)

    if pStop and result >= cons.TK_DBUS_ANSWER_TIME:
        message = f'WARNING: PERFORMANCE (DBUS) - acquiring "{pDbusIFName}" took too long ({int(result)}s)'
        if pPrintToConsole:
            log.consoleOut(message)
        else:
            log.log(cons.TK_LOG_LEVEL_INFO, message)

    return result


def checkAndSetRunning(pAppName: str, pUserName: str = "") -> bool:
    """Check whether application is already running.

    Args:
        pAppName: The application name to check.
        pUserName: The username (empty string for root).

    Returns:
        True if the application is already running, False otherwise.
    """
    # set up pidfile name
    pid_filename = pAppName if pUserName == "" else f"{pAppName}.{pUserName}"
    pidFile = os.path.join(cons.TK_LOG_TEMP_DIR, f"{pid_filename}.{cons.TK_LOG_PID_EXT}")

    processPid: str = "0"
    processCmd: str = ""
    isAlreadyRunning: bool = False
    isWritable: bool = True

    # check if we have pid file for the app
    if os.path.isfile(pidFile):
        fileStat = os.stat(pidFile)
        isWritable = bool(stat.S_IWUSR & fileStat.st_mode and fileStat.st_uid == os.getuid())

        if isWritable:
            with open(pidFile, "r") as pidfiler:
                processPid = pidfiler.readline(10).rstrip("\n").rstrip("\r")
                processPid = "0" if not processPid.isnumeric() else processPid

            if processPid != "0":
                procPidFile = os.path.join("/proc", processPid, "cmdline")
                if os.path.isfile(procPidFile):
                    try:
                        with open(procPidFile, "r") as pidfile:
                            processCmd = pidfile.readline()
                    except Exception:
                        processCmd = ""

    if pAppName in processCmd:
        isAlreadyRunning = True
        user_display = pUserName if pUserName != "" else "root"
        print(f'Timekpr-nExT "{pAppName}" is already running for user "{user_display}"')
    else:
        if os.path.islink(pidFile) or not isWritable:
            os.remove(pidFile)
        with open(pidFile, "w") as pidfilew:
            pidfilew.write(str(os.getpid()))

    return isAlreadyRunning


def killLeftoverUserProcesses(pUserName: str, pTimekprConfig: Any) -> None:
    """Kill leftover processes for user.

    Args:
        pUserName: The username whose processes to kill.
        pTimekprConfig: The timekpr configuration object.
    """
    global _PSUTIL
    if not _PSUTIL:
        return

    killTty: bool = False
    killGUI: bool = False
    killedProcesses: int = 0
    otherProcesses: int = 0

    # build up killing session types
    sessinTypesForKill = [
        rSessionType
        for rSessionType in pTimekprConfig.getTimekprSessionsCtrl()
        if rSessionType not in pTimekprConfig.getTimekprSessionsExcl()
    ]

    # check for graphical
    for sessionType in cons.TK_SESSION_TYPES_CTRL.split(";"):
        if sessionType in sessinTypesForKill:
            killGUI = True
            break

    # check for tty
    for sessionType in cons.TK_SESSION_TYPES_EXCL.split(";"):
        if sessionType in sessinTypesForKill:
            killTty = True
            break

    # get all processes for this user
    for userProc in psutil.process_iter():
        procInfo = userProc.as_dict(attrs=["pid", "ppid", "name", "username", "terminal"])
        if procInfo["username"] == pUserName:
            if procInfo["ppid"] in (0, 1):
                # normalize terminal (only real terminals are considered terminals)
                terminal = (
                    procInfo["terminal"]
                    if (procInfo["terminal"] is not None and "/dev/pts/" not in procInfo["terminal"])
                    else None
                )
                log.log(
                    cons.TK_LOG_LEVEL_INFO,
                    f"INFO: got leftover process, pid: {procInfo['pid']}, ppid: {procInfo['ppid']}, "
                    f"username: {procInfo['username']}, name: {procInfo['name']}, "
                    f"terminal: {procInfo['terminal']}, effective terminal: {terminal}",
                )

                if (terminal is not None and killTty) or (terminal is None and killGUI):
                    try:
                        userPrc = psutil.Process(procInfo["pid"])
                        if cons.TK_DEV_ACTIVE:
                            log.log(
                                cons.TK_LOG_LEVEL_INFO,
                                "DEVELOPMENT ACTIVE, not killing my own processes, sorry...",
                            )
                        else:
                            userPrc.terminate()
                    except psutil.Error as psErr:
                        log.log(
                            cons.TK_LOG_LEVEL_INFO,
                            f"ERROR: killing {procInfo['pid']} failed ({psErr})",
                        )
                    else:
                        killedProcesses += 1
                else:
                    log.log(
                        cons.TK_LOG_LEVEL_INFO,
                        f"INFO: NOT killing process {procInfo['pid']} as it's from sessions which are not being tracked",
                    )
            else:
                otherProcesses += 1

    log.log(
        cons.TK_LOG_LEVEL_INFO,
        f"INFO: {killedProcesses} session related processes were killed, "
        f"{otherProcesses} other processes for user were not killed",
    )


def findHourStartEndMinutes(
    pStr: str | None,
) -> tuple[int | str | None, int | None, int | None, bool | None]:
    """Parse hour configuration string to extract hour and minute limits.

    Args:
        pStr: Hour configuration string (e.g., "14", "!14", "14[00-30]").

    Returns:
        Tuple of (hour, start_minute, end_minute, unaccounted).
        All values are None if parsing fails.
    """
    hour: int | str | None = None
    sMin: int | None = None
    eMin: int | None = None
    uacc: bool | None = None

    if pStr is None:
        return hour, sMin, eMin, uacc

    ln = len(pStr)

    if ln > 0:
        # is hour unaccounted
        uacc = pStr[0] == "!"
        # in case of unlimited hour actual len is smaller
        ln = ln - 1 if uacc else ln

        # get hour (ex: 1 or 11)
        if 1 <= ln <= 2:
            hour = pStr[1:] if uacc else pStr
            sMin = 0
            eMin = 60
        # get hours and minutes (ex: 1[1:1] or 11[11:22])
        elif 6 <= ln <= 9:
            beg = 1 if uacc else 0
            st = pStr.find("[")
            sep = pStr.find("-")
            sep = sep if sep >= 0 else pStr.find(":")
            en = pStr.find("]")

            if st < 0 or en < 0 or sep < 0 or not st < sep < en:
                pass
            else:
                try:
                    hour = int(pStr[beg:st])
                    sMin = int(pStr[st + 1 : sep])
                    eMin = int(pStr[sep + 1 : en])
                    # validate ranges
                    if not (0 <= hour <= 23):
                        raise ValueError("Hour out of range")
                    if not (0 <= sMin <= 60):
                        raise ValueError("Start minute out of range")
                    if not (0 <= eMin <= 60):
                        raise ValueError("End minute out of range")
                    if not (sMin < eMin):
                        raise ValueError("Start must be less than end")
                except (ValueError, ZeroDivisionError):
                    hour = None
                    sMin = None
                    eMin = None
                    uacc = None

    return hour, sMin, eMin, uacc


def splitConfigValueNameParam(pStr: str) -> tuple[str | None, str | None]:
    """Separate value and param in brackets.

    Args:
        pStr: Configuration string (e.g., "firefox[Firefox browser]").

    Returns:
        Tuple of (value, param). Both are None if parsing fails.
    """
    value: str | None = None
    param: str | None = None

    if len(pStr) < 2:
        pass
    else:
        try:
            # find description ("") is for backwards compatibility
            st = pStr.find('("')
            en = pStr.find('")')
            ln = 1 if st < 0 else 2

            # new style config
            st = pStr.find("[") if st < 0 else st
            en = pStr.find("]") if en < 0 else en
            st = en if st < 0 else st

            value = pStr[0 : st if st > 0 else len(pStr)]
            param = "" if st < 0 else pStr[st + ln : en if en >= 0 else len(pStr)]
        except Exception:
            value = None
            param = None

    return value, param
