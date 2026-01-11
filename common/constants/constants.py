"""
Constants for timekpr-next.

This module defines all constants used throughout the application,
including configuration values, D-Bus paths, and default settings.

Created on Aug 28, 2018
@author: mjasnik

Type hints added as part of Milestone 1 modernization.
"""

from __future__ import annotations

# imports
import gettext
import locale
from datetime import datetime
from typing import TYPE_CHECKING, Any, Final

# timekpr imports
from timekpr.common.constants import messages as msg

if TYPE_CHECKING:
    pass

# dbus import - needed at runtime for TK_PRIO_CONF
import dbus

# ## constants ##
# version (in case config is corrupt or smth like that)
TK_VERSION: Final[str] = "0.5.8"
TK_DEV_ACTIVE: Final[bool] = False  # change this accordingly when running in DEV or PROD
TK_DEV_BUS: Final[str] = "ses"  # this sets up which bus to use for development (sys or ses)
TK_DEV_SUPPORT_PAGE: Final[str] = "https://tinyurl.com/yc9x85v2"

# formats
TK_DATETIME_FORMAT: Final[str] = "%Y-%m-%d %H:%M:%S"
TK_LOG_DATETIME_FORMAT: Final[str] = "%Y-%m-%d %H:%M:%S.%f"
TK_DATETIME_START: Final[datetime] = datetime(2018, 1, 1)

# logging levels
TK_LOG_LEVEL_NONE: Final[int] = 0
TK_LOG_LEVEL_INFO: Final[int] = 1
TK_LOG_LEVEL_DEBUG: Final[int] = 2
TK_LOG_LEVEL_EXTRA_DEBUG: Final[int] = 3
# logging properties
TK_LOG_L: Final[str] = "lvl"
TK_LOG_D: Final[str] = "dir"
TK_LOG_W: Final[str] = "who"
TK_LOG_U: Final[str] = "user"
TK_LOG_TEMP_DIR: Final[str] = "/tmp"
TK_LOG_PID_EXT: Final[str] = "pid"
# logging clients
TK_LOG_OWNER_SRV: Final[int] = 0
TK_LOG_OWNER_CLIENT: Final[int] = 1
TK_LOG_OWNER_ADMIN: Final[int] = 2
TK_LOG_OWNER_ADMIN_SU: Final[int] = 3
# default event count for log file flush
TK_LOG_AUTO_FLUSH_EVT_CNT: Final[int] = 42

# client config and default values
TK_CL_NOTIF_MAX: Final[int] = 60
TK_CL_NOTIF_TMO: Final[int] = 3
TK_CL_NOTIF_CRIT_TMO: Final[int] = 10
TK_CL_NOTIF_SND_TYPE: Final[str] = "sound-name"  # can be sound-name or sound-file
TK_CL_NOTIF_SND_FILE_WARN: Final[str] = "/usr/share/sounds/freedesktop/stereo/dialog-information.oga"
TK_CL_NOTIF_SND_FILE_CRITICAL: Final[str] = "/usr/share/sounds/freedesktop/stereo/dialog-error.oga"
TK_CL_NOTIF_SND_NAME_WARNING: Final[str] = "bell-window-system"
TK_CL_NOTIF_SND_NAME_IMPORTANT: Final[str] = "dialog-warning"
TK_CL_INF_FULL: Final[str] = "F"
TK_CL_INF_SAVED: Final[str] = "S"
TK_CL_INF_RT: Final[str] = "R"

# ## files and locations ##
# users and login configuration
TK_USERS_FILE: Final[str] = "/etc/passwd"
TK_USER_LIMITS_FILE: Final[list[str]] = ["/etc/login.defs", "/usr/etc/login.defs"]
# backup extension
TK_BACK_EXT: Final[str] = ".prev"
# log files
TK_LOG_USER: Final[str] = "<USER>"
TK_LOG_FILE: Final[str] = "timekpr.log"
TK_LOG_FILE_CLIENT: Final[str] = "timekprc.<USER>.log"
TK_LOG_FILE_ADMIN: Final[str] = "timekpra.<USER>.log"
TK_LOG_FILE_ADMIN_SU: Final[str] = "timekpra.su.log"
# main config file
TK_MAIN_CONFIG_DIR: Final[str] = "/etc/timekpr"
# runtime directory for timekpr user configuration files
TK_CONFIG_DIR: Final[str] = "/var/lib/timekpr/config"
# runtime directory for timekpr time control files
TK_WORK_DIR: Final[str] = "/var/lib/timekpr/work"
# directory for shared files (images, gui definitions, etc.)
TK_SHARED_DIR: Final[str] = "/usr/share/timekpr"
# directory for log files
TK_LOGFILE_DIR: Final[str] = "/var/log"
# localization
TK_LOCALIZATION_DIR: Final[str] = "/usr/share/locale"

# ## development ##
# main config file
TK_MAIN_CONFIG_DIR_DEV: Final[str] = "../resource/server"
# runtime directory for timekpr user configuration files
TK_CONFIG_DIR_DEV: Final[str] = "../../runtime.tmp"
# runtime directory for timekpr time control files
TK_WORK_DIR_DEV: Final[str] = "../../runtime.tmp"
# directory for shared files (images, gui definitions, etc.)
TK_SHARED_DIR_DEV: Final[str] = "../resource"
# directory for log files
TK_LOGFILE_DIR_DEV: Final[str] = "../../runtime.tmp"
# localization
TK_LOCALIZATION_DIR_DEV: Final[str] = "../resource/locale"

# retry cnt for various actions
TK_MAX_RETRIES: Final[int] = 5
# max symbols to search for pattern in cmdline for PlayTime
TK_MAX_CMD_SRCH: Final[int] = 512

# ## dbus ##
# common
TK_DBUS_PROPERTIES_INTERFACE: Final[str] = "org.freedesktop.DBus.Properties"

# login1
TK_DBUS_L1_OBJECT: Final[str] = "org.freedesktop.login1"
TK_DBUS_L1_PATH: Final[str] = "/org/freedesktop/login1"
TK_DBUS_L1_MANAGER_INTERFACE: Final[str] = "org.freedesktop.login1.Manager"

# ck
TK_DBUS_CK_OBJECT: Final[str] = "org.freedesktop.ConsoleKit"
TK_DBUS_CK_PATH: Final[str] = "/org/freedesktop/ConsoleKit"
TK_DBUS_CK_MANAGER_INTERFACE: Final[str] = "org.freedesktop.ConsoleKit.Manager"

# seat / user / session / screensaver
TK_DBUS_SEAT_OBJECT: Final[str] = "org.freedesktop.login1.Seat"
TK_DBUS_USER_OBJECT: Final[str] = "org.freedesktop.login1.User"
TK_DBUS_SESSION_OBJECT: Final[str] = "org.freedesktop.login1.Session"

# path / objects / interfaces
TK_DBUS_BUS_NAME: Final[str] = "com.timekpr.server"
TK_DBUS_SERVER_PATH: Final[str] = "/com/timekpr/server"
TK_DBUS_ADMIN_INTERFACE: Final[str] = "com.timekpr.server.admin"
TK_DBUS_USER_NOTIF_PATH_PREFIX: Final[str] = "/com/timekpr/server/user/"
TK_DBUS_USER_NOTIF_INTERFACE: Final[str] = "com.timekpr.server.user.notifications"
TK_DBUS_USER_LIMITS_INTERFACE: Final[str] = "com.timekpr.server.user.limits"
TK_DBUS_USER_SESSION_ATTRIBUTE_INTERFACE: Final[str] = "com.timekpr.server.user.sessionattributes"
TK_DBUS_USER_ADMIN_INTERFACE: Final[str] = "com.timekpr.server.user.admin"

# actual user session validation and control
TK_CTRL_SCR_N: Final[str] = "scrs"
TK_CTRL_SCR_K: Final[str] = "scrs:key"
TK_CTRL_SCR_R: Final[str] = "scrs:retr"

# WORKAROUNDS section for use in Gnome and similar
# (almost everyone makes their own screensaver dbus interface these days, KDE is not)
TK_SCR_XDGCD_OVERRIDE: Final[list[list[str]]] = [["unity", "gnome"], ["kde", "freedesktop"]]

# DBUS performance measurement
TK_DBUS_ANSWER_TIME: Final[int] = 3

# user and their restriction constants
TK_CTRL_UID: Final[str] = "UID"  # user id
TK_CTRL_UNAME: Final[str] = "UNAME"  # user name
TK_CTRL_UPATH: Final[str] = "UPATH"  # user path on dbus
TK_CTRL_FCNTD: Final[str] = "FCNTD"  # final countdown
TK_CTRL_RESTY: Final[str] = "RESTY"  # restriction type: lock, suspend, suspendwake, terminate, kill, shutdown
TK_CTRL_RTDEL: Final[str] = "RTDEL"  # retry delay before next attempt to enforce restrictions
TK_CTRL_RTDEA: Final[str] = "RTDEA"  # retry delay (additional delay for lock in case of suspend)
TK_CTRL_USACT: Final[str] = "USACT"  # whether user is active
TK_CTRL_USLCK: Final[str] = "USLCK"  # whether user screen is locked
TK_CTRL_USWKU: Final[str] = "USWKU"  # wake up time for computer if one is specified
TK_CTRL_LCDEL: Final[int] = 1  # lock cycle delay (how many ticks happen before repetitive lock)
TK_CTRL_SCDEL: Final[int] = 20  # suspend cycle delay (how many ticks happen before repetitive suspend)
# restriction / lockout types
TK_CTRL_RES_L: Final[str] = "lock"
TK_CTRL_RES_S: Final[str] = "suspend"
TK_CTRL_RES_W: Final[str] = "suspendwake"
TK_CTRL_RES_T: Final[str] = "terminate"
TK_CTRL_RES_K: Final[str] = "kill"
TK_CTRL_RES_D: Final[str] = "shutdown"
# wake up RTC file
TK_CTRL_WKUPF: Final[str] = "/sys/class/rtc/rtc0/wakealarm"

# session properties
TK_CTRL_DBUS_SESS_OBJ: Final[str] = "SESSION_OBJECT"
TK_CTRL_DBUS_SESS_IF: Final[str] = "SESSION_INTERFACE"
TK_CTRL_DBUS_SESS_PROP_IF: Final[str] = "SESSION_PROPERTIES_INTERFACE"
TK_CTRL_DBUS_SESS_PROP: Final[str] = "SESSION_STATIC_PROPERTIES"

# limit configuration
TK_CTRL_NDAY: Final[str] = "NEXTDAY"  # next day idx
TK_CTRL_PDAY: Final[str] = "PREVDAY"  # previous day idx
TK_CTRL_LIMITD: Final[str] = "LIMITD"  # limit idx / today
TK_CTRL_LEFTD: Final[str] = "LEFTD"  # time left today idx
TK_CTRL_LEFT: Final[str] = "LEFT"  # time left idx (continuously)
TK_CTRL_LEFTW: Final[str] = "LEFTW"  # time left for week
TK_CTRL_LEFTM: Final[str] = "LEFTM"  # time left for month
TK_CTRL_LCHECK: Final[str] = "LCHK"  # last checked idx
TK_CTRL_LSAVE: Final[str] = "LSAVE"  # last saved idx
TK_CTRL_LMOD: Final[str] = "LMOD"  # file modification idx (control)
TK_CTRL_LCMOD: Final[str] = "LMCOD"  # file modification idx (config)
TK_CTRL_LIMITW: Final[str] = "LIMITW"  # left per week idx
TK_CTRL_LIMITM: Final[str] = "LIMITM"  # left per month idx
TK_CTRL_ACT: Final[str] = "ACTIVE"  # is hour enabled
TK_CTRL_UACC: Final[str] = "UACC"  # is hour unaccounted
TK_CTRL_SLEEP: Final[str] = "SLEEP"  # time spent in "inactive"
TK_CTRL_SPENT: Final[str] = "SPENT"  # time spent in this session
TK_CTRL_SPENTBD: Final[str] = "SPENTBD"  # time balance spent in this day
TK_CTRL_SPENTH: Final[str] = "SPENTH"  # time spent in this hour
TK_CTRL_SPENTD: Final[str] = "SPENTD"  # time spent in this day
TK_CTRL_SPENTW: Final[str] = "SPENTW"  # time spent for week
TK_CTRL_SPENTM: Final[str] = "SPENTM"  # time spent for month
TK_CTRL_SMIN: Final[str] = "STARTMIN"  # start minute in this hour
TK_CTRL_EMIN: Final[str] = "ENDMIN"  # end minute in this hour
TK_CTRL_INT: Final[str] = "INTERVALS"  # intervals of time available to user
TK_CTRL_TRACK: Final[str] = "TRACKI"  # whether to track inactive sessions
TK_CTRL_HIDEI: Final[str] = "HIDEI"  # whether to hide timekpr icon
TK_CTRL_TNL: Final[str] = "TNL"  # time not limited
TK_CTRL_PTTLE: Final[str] = "PTTLE"  # PlayTime enabled
TK_CTRL_PTCNT: Final[str] = "PTCNT"  # PlayTime counters
TK_CTRL_PTSPD: Final[str] = "PTSPD"  # time spent for PlayTime
TK_CTRL_PTLPD: Final[str] = "PTLPD"  # time left for PlayTime
TK_CTRL_PTTLO: Final[str] = "PTTLO"  # PlayTime limit override
TK_CTRL_PTAUH: Final[str] = "PTAUH"  # PlayTime allowed during unaccounted intervals
TK_CTRL_PTLMT: Final[str] = "PTLMT"  # time limits for each day for PlayTime
TK_CTRL_PTLST: Final[str] = "PTLST"  # process list for PlayTime
TK_CTRL_PTLSTC: Final[str] = "PTLSTC"  # process list count for PlayTime

# notification limits
TK_NOTIF_LEFT: Final[str] = "LEFT"
TK_NOTIF_INTERVAL: Final[str] = "INTERVAL"
TK_NOTIF_URGENCY: Final[str] = "URGENCY"

# notification idx config
TK_ICON_NOTIF: Final[str] = "NOTIF-ICON"
TK_ICON_STAT: Final[str] = "STATUS-ICON"
TK_DBUS_PRIO: Final[str] = "DBUS-PRIO"

# session types (and whether they are subject to termination)
# "unspecified" (for cron PAM sessions and suchalike), "tty" (for text logins)
# or "x11"/"mir"/"wayland" (for graphical logins).
TK_SESSION_TYPES_CTRL: Final[str] = "x11;wayland;mir"
TK_SESSION_TYPES_EXCL: Final[str] = "tty;unspecified"
# exclude users (test user for timekpr and all known login managers)
TK_USERS_TEST: Final[str] = "testtimekpr"
TK_USERS_LOGIN_MANAGERS: Final[str] = "gdm;gdm3;kdm;lightdm;mdm;lxdm;xdm;sddm;cdm"
TK_USERS_EXCL: Final[str] = f"{TK_USERS_TEST};{TK_USERS_LOGIN_MANAGERS}"

# ## user defaults ##
# default value for allowed hours
TK_ALLOWED_HOURS: Final[str] = "0;1;2;3;4;5;6;7;8;9;10;11;12;13;14;15;16;17;18;19;20;21;22;23"
# default value for allowed week days
TK_ALLOWED_WEEKDAYS: Final[str] = "1;2;3;4;5;6;7"
# default value for limit per minute
TK_LIMIT_PER_MINUTE: Final[int] = 60
# default value for limit per hour
TK_LIMIT_PER_HOUR: Final[int] = 3600
# default value for limit per day
TK_LIMIT_PER_DAY: Final[int] = 86400
# default value for limit per week
TK_LIMIT_PER_WEEK: Final[int] = TK_LIMIT_PER_DAY * 7
# default value for limit per month
TK_LIMIT_PER_MONTH: Final[int] = TK_LIMIT_PER_DAY * 31
# default value for limit per every weekday
TK_LIMITS_PER_WEEKDAYS: Final[str] = ";".join([str(TK_LIMIT_PER_DAY)] * 7)
# default value for notification levels
TK_NOTIFICATION_LEVELS: Final[str] = "3600[3];1800[2];600[1];300[0]"
TK_PT_NOTIFICATION_LEVELS: Final[str] = "180[1]"

# ## user PlayTime defaults ##
# enabled
TK_PLAYTIME_ENABLED: Final[bool] = False
# default value for allowed week days
TK_PLAYTIME_ALLOWED_WEEKDAYS: Final[str] = "1;2;3;4;5;6;7"
# how much PlayTime is allowed per allowed days
TK_PLAYTIME_LIMITS_PER_WEEKDAYS: Final[str] = "0;0;0;0;0;0;0"

# ## default values for control ##
# time control
# in-memory poll time
TK_POLLTIME: Final[int] = 3
# flush interval
TK_SAVE_INTERVAL: Final[int] = 30
# time left for putting user on kill list
TK_TERMINATION_TIME: Final[int] = 15
# time left for final warning time
TK_FINAL_COUNTDOWN_TIME: Final[int] = 10
# time left for final notification time
TK_FINAL_NOTIFICATION_TIME: Final[int] = 60
# default value for tracking inactive sessions
TK_TRACK_INACTIVE: Final[bool] = False
# default value for hiding tray icon
TK_HIDE_TRAY_ICON: Final[bool] = False

# ## files ##
# config
TK_MAIN_CONFIG_FILE: Final[str] = "timekpr.conf"
TK_USER_CONFIG_FILE: Final[str] = "timekpr.%s.conf"
TK_UNAME_SRCH_LN_LMT: Final[int] = 10  # line count for verifying username in first n lines

# ## timekpr notification config ##
# priorities
TK_PRIO_LOW: Final[str] = "low"
TK_PRIO_NORMAL: Final[str] = "normal"
TK_PRIO_WARNING: Final[str] = "warning"
TK_PRIO_IMPORTANT: Final[str] = "important"
TK_PRIO_CRITICAL: Final[str] = "critical"
TK_PRIO_IMPORTANT_INFO: Final[str] = "important_info"
TK_PRIO_UACC: Final[str] = "unaccounted"

# notification levels mapping from / to codes
TK_PRIO_LVL_MAP: Final[dict[str, str]] = {
    "4": TK_PRIO_UACC,
    "3": TK_PRIO_LOW,
    "2": TK_PRIO_WARNING,
    "1": TK_PRIO_IMPORTANT,
    "0": TK_PRIO_CRITICAL,
    TK_PRIO_UACC: "4",
    TK_PRIO_LOW: "3",
    TK_PRIO_WARNING: "2",
    TK_PRIO_IMPORTANT: "1",
    TK_PRIO_CRITICAL: "0",
}

# Priority configuration - maps priority names to icon and D-Bus priority settings
TK_PRIO_CONF: dict[str, dict[str, Any]] = {}
TK_PRIO_CONF["logo"] = {
    TK_ICON_STAT: "timekpr-logo.svg",
    TK_ICON_NOTIF: "dialog-information",
    TK_DBUS_PRIO: dbus.Byte(0, variant_level=1),
}
TK_PRIO_CONF["client-logo"] = {
    TK_ICON_STAT: "timekpr-client-logo.svg",
    TK_ICON_NOTIF: "dialog-information",
    TK_DBUS_PRIO: dbus.Byte(0, variant_level=1),
}
TK_PRIO_CONF["unlimited"] = {
    TK_ICON_STAT: "timekpr-padlock-unlimited-green.svg",
    TK_ICON_NOTIF: "dialog-information",
    TK_DBUS_PRIO: dbus.Byte(0, variant_level=1),
}
TK_PRIO_CONF[TK_PRIO_LOW] = {
    TK_ICON_STAT: "timekpr-padlock-limited-green.svg",
    TK_ICON_NOTIF: "dialog-information",
    TK_DBUS_PRIO: dbus.Byte(0, variant_level=1),
}
TK_PRIO_CONF[TK_PRIO_NORMAL] = {
    TK_ICON_STAT: "timekpr-padlock-limited-green.svg",
    TK_ICON_NOTIF: "dialog-information",
    TK_DBUS_PRIO: dbus.Byte(1, variant_level=1),
}
TK_PRIO_CONF[TK_PRIO_WARNING] = {
    TK_ICON_STAT: "timekpr-padlock-limited-yellow.svg",
    TK_ICON_NOTIF: "dialog-warning",
    TK_DBUS_PRIO: dbus.Byte(1, variant_level=1),
}
TK_PRIO_CONF[TK_PRIO_IMPORTANT] = {
    TK_ICON_STAT: "timekpr-padlock-limited-red.svg",
    TK_ICON_NOTIF: "dialog-warning",
    TK_DBUS_PRIO: dbus.Byte(1, variant_level=1),
}
TK_PRIO_CONF[TK_PRIO_CRITICAL] = {
    TK_ICON_STAT: "timekpr-padlock-limited-red.svg",
    TK_ICON_NOTIF: "dialog-error",
    TK_DBUS_PRIO: dbus.Byte(2, variant_level=1),
}
TK_PRIO_CONF[TK_PRIO_IMPORTANT_INFO] = {
    TK_ICON_STAT: "timekpr-padlock-limited-yellow.svg",
    TK_ICON_NOTIF: "dialog-information",
    TK_DBUS_PRIO: dbus.Byte(1, variant_level=1),
}
TK_PRIO_CONF[TK_PRIO_UACC] = {
    TK_ICON_STAT: "timekpr-padlock-limited-uacc.svg",
    TK_ICON_NOTIF: "dialog-warning",
    TK_DBUS_PRIO: dbus.Byte(1, variant_level=1),
}

# ## Localization initialization ##
# init python gettext
gettext.bindtextdomain("timekpr", TK_LOCALIZATION_DIR if not TK_DEV_ACTIVE else TK_LOCALIZATION_DIR_DEV)
gettext.textdomain("timekpr")
# init actual libc gettext
locale.bindtextdomain("timekpr", TK_LOCALIZATION_DIR if not TK_DEV_ACTIVE else TK_LOCALIZATION_DIR_DEV)
locale.textdomain("timekpr")

# define admin commands (currently empty, reserved for future use)
TK_ADMIN_COMMANDS: Final[dict[str, str]] = {}

# define user admin commands
TK_USER_ADMIN_COMMANDS: dict[str, str] = {
    "--help": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_HELP')}:\n    timekpra --help",
    "--userlist": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_USERLIST')}:\n    timekpra --userlist",
    "--userinfo": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_USERCONFIG')}:\n    timekpra --userinfo 'testuser'",
    "--userinfort": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_USERCONFIGRT')}:\n    timekpra --userinfort 'testuser'",
    "--setalloweddays": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETALLOWEDDAYS')}:\n    timekpra --setalloweddays 'testuser' '1;2;3;4;5'",
    "--setallowedhours": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETALLOWEDHOURS')}:\n    timekpra --setallowedhours 'testuser' 'ALL' '7;8;9;10;11[00-30];!14;!15;17;18;19;20[00-45]'",
    "--settimelimits": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETTIMELIMITS')}:\n    timekpra --settimelimits 'testuser' '7200;7200;7200;7200;10800'",
    "--settimelimitweek": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETTIMELIMITWK')}:\n    timekpra --settimelimitweek 'testuser' '50000'",
    "--settimelimitmonth": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETTIMELIMITMON')}:\n    timekpra --settimelimitmonth 'testuser' '200000'",
    "--settrackinactive": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETTRACKINACTIVE')}:\n    timekpra --settrackinactive 'testuser' 'false'",
    "--sethidetrayicon": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETHIDETRAYICON')}:\n    timekpra --sethidetrayicon 'testuser' 'false'",
    "--setlockouttype": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETLOCKOUTTYPE')}:\n    timekpra --setlockouttype 'testuser' 'terminate'\n    timekpra --setlockouttype 'testuser' 'suspendwake;7;18'",
    "--settimeleft": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETTIMELEFT')}:\n    timekpra --settimeleft 'testuser' '+' 3600",
    "--setplaytimeenabled": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETPLAYTIMEENABLED')}:\n    timekpra --setplaytimeenabled 'testuser' 'false'",
    "--setplaytimelimitoverride": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETPLAYTIMELIMITOVERRIDE')}:\n    timekpra --setplaytimelimitoverride 'testuser' 'false'",
    "--setplaytimeunaccountedintervalsflag": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETPLAYTIMEUNACCOUNTEDINTARVALSFLAG')}:\n    timekpra --setplaytimeunaccountedintervalsflag 'testuser' 'false'",
    "--setplaytimealloweddays": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETPLAYTIMEALLOWEDDAYS')}:\n    timekpra --setplaytimealloweddays 'testuser' '1;2;3;4;5'",
    "--setplaytimelimits": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETPLAYTIMELIMITS')}:\n    timekpra --setplaytimelimits 'testuser' '1800;1800;1800;1800;3600'",
    "--setplaytimeactivities": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETPLAYTIMEACTIVITIES')}:\n    timekpra --setplaytimeactivities 'testuser' 'DOOMEternalx64vk.exe[Doom Eternal];csgo_linux[CS: GO];firefox[Firefox browser]'",
    "--setplaytimeleft": f"{msg.getTranslation('TK_MSG_USER_ADMIN_CMD_SETPLAYTIMELEFT')}:\n    timekpra --setplaytimeleft 'testuser' '+' 3600",
}


def getNotificationPrioriy(pPriority: str) -> str:
    """Get the proper notification level.

    Args:
        pPriority: The priority string to look up.

    Returns:
        The priority string if found in TK_PRIO_CONF, otherwise "logo".
    """
    if pPriority in TK_PRIO_CONF:
        return pPriority
    return "logo"


# Message codes for use in notifications
TK_MSG_CODE_TIMEUNLIMITED: Final[str] = "TIME_UNLIMITED"
TK_MSG_CODE_TIMELEFT: Final[str] = "TIME_LEFT"
TK_MSG_CODE_TIMECRITICAL: Final[str] = "TIME_CRITICAL"
TK_MSG_CODE_TIMELEFTCHANGED: Final[str] = "TIME_LIMIT_CHANGED"
TK_MSG_CODE_TIMECONFIGCHANGED: Final[str] = "TIME_CONFIG_CHANGED"
TK_MSG_CODE_REMOTE_COMMUNICATION_ERROR: Final[str] = "TIMEKPR_REMOTE_COMMUNICATION_ERROR"
TK_MSG_CODE_REMOTE_INVOCATION_ERROR: Final[str] = "TIMEKPR_REMOTE_INVOCATION_ERROR"
TK_MSG_CODE_ICON_INIT_ERROR: Final[str] = "TIMEKPR_ICON_INIT_ERROR"
TK_MSG_CODE_FEATURE_SCR_NOT_AVAILABLE_ERROR: Final[str] = "TIMEKPR_SCR_FEATURE_NOT_AVAILABLE_ERROR"
