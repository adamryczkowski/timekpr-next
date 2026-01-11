"""Notification manager for timekpr-next.

Created on Aug 28, 2018

@author: mjasnik
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any, Callable

import dbus.service

from timekpr.common.constants import constants as cons
from timekpr.common.log import log

if TYPE_CHECKING:
    import dbus


class timekprNotificationManager(dbus.service.Object):
    """Notification manager for sending D-Bus signals about time limits."""

    # --------------- initialization / control methods --------------- #

    def __init__(
        self,
        pBusName: dbus.service.BusName,
        pUserName: str,
        pTimekprConfig: Any,
    ) -> None:
        """Initialize notification manager.

        Args:
            pBusName: D-Bus bus name for the service.
            pUserName: Username for this notification manager.
            pTimekprConfig: Timekpr configuration object.
        """
        log.log(cons.TK_LOG_LEVEL_INFO, "start init notifications")

        # config
        self._timekprConfig: Any = pTimekprConfig

        # last notification
        self._userName: str = pUserName
        self._userNameDBUS: str = self._userName.replace(".", "").replace("-", "")
        self._lastNotified: datetime = datetime.now().replace(microsecond=0)
        self._notificationLvl: int = -1
        self._prevNotificationLvl: int = -1

        # ## define notifications levels
        # notifications are calculated as more than specified limit in ascending order, e.g. if there is 2400 seconds
        # left, it means that (3600 > 2400 > 1800) second level is chosen
        self._notificationLimits: tuple[dict[str, Callable[[], int] | str], ...] = (
            #  ## historical config, just for reference ##
            #  {cons.TK_NOTIF_LEFT: 3600*2, cons.TK_NOTIF_INTERVAL: 3600*2, cons.TK_NOTIF_URGENCY: cons.TK_PRIO_LOW}
            # ,{cons.TK_NOTIF_LEFT: 3600, cons.TK_NOTIF_INTERVAL: 3600, cons.TK_NOTIF_URGENCY: cons.TK_PRIO_LOW}
            # ,{cons.TK_NOTIF_LEFT: 1800, cons.TK_NOTIF_INTERVAL: 1800, cons.TK_NOTIF_URGENCY: cons.TK_PRIO_NORMAL}
            # ,{cons.TK_NOTIF_LEFT: 300, cons.TK_NOTIF_INTERVAL: 600, cons.TK_NOTIF_URGENCY: cons.TK_PRIO_WARNING}
            # ,{cons.TK_NOTIF_LEFT: 60, cons.TK_NOTIF_INTERVAL: 120, cons.TK_NOTIF_URGENCY: cons.TK_PRIO_IMPORTANT}
            # ,{cons.TK_NOTIF_LEFT: 0, cons.TK_NOTIF_INTERVAL:60, cons.TK_NOTIF_URGENCY: cons.TK_PRIO_CRITICAL}
            # ,{cons.TK_NOTIF_LEFT: -cons.TK_LIMIT_PER_DAY*31, cons.TK_NOTIF_INTERVAL: 10, cons.TK_NOTIF_URGENCY: cons.TK_PRIO_CRITICAL}
            # ## since notifications are client responsibility, but we still need to send them at some point, so this is a placeholder config ##
            # ## notification levels should not matter anymore, when message arrives to client, it will calc prio depending on it's config ##
            {
                cons.TK_NOTIF_LEFT: self._timekprConfig.getTimekprFinalNotificationTime,
                cons.TK_NOTIF_INTERVAL: self._getTwoDaysTime,
                cons.TK_NOTIF_URGENCY: cons.TK_PRIO_LOW,
            },
            {
                cons.TK_NOTIF_LEFT: self._getZeroDaysTime,
                cons.TK_NOTIF_INTERVAL: self._timekprConfig.getTimekprFinalNotificationTime,
                cons.TK_NOTIF_URGENCY: cons.TK_PRIO_CRITICAL,
            },
            {
                cons.TK_NOTIF_LEFT: self._getLongestTimeNeg,
                cons.TK_NOTIF_INTERVAL: self._getLongestTime,
                cons.TK_NOTIF_URGENCY: cons.TK_PRIO_CRITICAL,
            },
        )

        # init DBUS
        super().__init__(pBusName, cons.TK_DBUS_USER_NOTIF_PATH_PREFIX + self._userNameDBUS)

        log.log(cons.TK_LOG_LEVEL_INFO, "finish init notifications")

    # --------------- helper methods --------------- #

    def _getLongestTime(self) -> int:
        """Get the maximum time ceiling for comparison.

        Returns:
            Maximum time in seconds (31 days).
        """
        return cons.TK_LIMIT_PER_DAY * 31

    def _getLongestTimeNeg(self) -> int:
        """Get the minimum time floor for comparison.

        Returns:
            Negative maximum time in seconds.
        """
        return -self._getLongestTime()

    def _getTwoDaysTime(self) -> int:
        """Get two days worth of time.

        Returns:
            Two days in seconds.
        """
        return cons.TK_LIMIT_PER_DAY * 2

    def _getZeroDaysTime(self) -> int:
        """Get zero time.

        Returns:
            Zero.
        """
        return 0

    # --------------- worker methods --------------- #

    def deInitUser(self) -> None:
        """Leave the D-Bus connection."""
        super().remove_from_connection()

    def processTimeLeft(self, pForce: bool, pTimeValues: dict[str, Any]) -> None:
        """Process notifications and send signals if needed.

        Args:
            pForce: Force sending notification regardless of timing.
            pTimeValues: Dictionary containing time values for the user.
        """
        log.log(cons.TK_LOG_LEVEL_EXTRA_DEBUG, "start processTimeLeft")

        # save old level
        self._prevNotificationLvl = self._notificationLvl

        # defaults
        newNotificatonLvl: int = -1
        effectiveDatetime: datetime = datetime.now().replace(microsecond=0)

        # find current limit
        for i in self._notificationLimits:
            # set up new level
            newNotificatonLvl += 1
            # check
            left_func = i[cons.TK_NOTIF_LEFT]
            if callable(left_func) and pTimeValues[cons.TK_CTRL_LEFT] >= left_func():
                # set up new level
                self._notificationLvl = newNotificatonLvl
                # we found what we needed
                break

        # timeleft
        timeLeft: dbus.Dictionary = dbus.Dictionary({}, signature="si")
        timeLeft[cons.TK_CTRL_LEFTD] = int(pTimeValues[cons.TK_CTRL_LEFTD])
        timeLeft[cons.TK_CTRL_LEFT] = int(pTimeValues[cons.TK_CTRL_LEFT])
        timeLeft[cons.TK_CTRL_SPENT] = int(pTimeValues[cons.TK_CTRL_SPENT])
        timeLeft[cons.TK_CTRL_SPENTW] = int(pTimeValues[cons.TK_CTRL_SPENTW])
        timeLeft[cons.TK_CTRL_SPENTM] = int(pTimeValues[cons.TK_CTRL_SPENTM])
        timeLeft[cons.TK_CTRL_SLEEP] = int(pTimeValues[cons.TK_CTRL_SLEEP])
        timeLeft[cons.TK_CTRL_TRACK] = 1 if pTimeValues[cons.TK_CTRL_TRACK] else 0
        timeLeft[cons.TK_CTRL_HIDEI] = 1 if pTimeValues[cons.TK_CTRL_HIDEI] else 0
        timeLeft[cons.TK_CTRL_TNL] = pTimeValues[cons.TK_CTRL_TNL]
        # include PlayTime (if enabled, check is done for couple of mandatory values)
        if cons.TK_CTRL_PTTLO in pTimeValues and cons.TK_CTRL_PTSPD in pTimeValues:
            timeLeft[cons.TK_CTRL_PTTLO] = 1 if pTimeValues[cons.TK_CTRL_PTTLO] else 0
            timeLeft[cons.TK_CTRL_PTAUH] = 1 if pTimeValues[cons.TK_CTRL_PTAUH] else 0
            timeLeft[cons.TK_CTRL_PTSPD] = int(pTimeValues[cons.TK_CTRL_PTSPD])
            timeLeft[cons.TK_CTRL_PTLPD] = int(pTimeValues[cons.TK_CTRL_PTLPD])
            timeLeft[cons.TK_CTRL_PTLSTC] = int(pTimeValues[cons.TK_CTRL_PTLSTC])

        # save calculated urgency (calculated may get overridden by uacc)
        notifUrgency: str = (
            cons.TK_PRIO_UACC
            if pTimeValues[cons.TK_CTRL_UACC]
            else str(self._notificationLimits[self._notificationLvl][cons.TK_NOTIF_URGENCY])
        )

        # inform clients about time left in any case
        self.timeLeft(notifUrgency, timeLeft)

        # get interval function
        interval_func = self._notificationLimits[self._notificationLvl][cons.TK_NOTIF_INTERVAL]
        interval_value = interval_func() if callable(interval_func) else 0

        # if notification levels changed (and it was not the first iteration)
        if (
            (pForce)
            or (self._notificationLvl != self._prevNotificationLvl)
            or (
                abs((effectiveDatetime - self._lastNotified).total_seconds()) >= interval_value
                and not pTimeValues[cons.TK_CTRL_UACC]
            )
        ):
            # set up last notified
            self._lastNotified = effectiveDatetime

            # if time left is whole day, we have no limit (as an additonal limit is the hours, so check if accounting is actually correct)
            if timeLeft[cons.TK_CTRL_TNL] > 0:
                # we send no limit just once
                if self._prevNotificationLvl < 0 or pForce:
                    # no limit
                    self.timeNoLimitNotification(cons.TK_PRIO_LOW)
            else:
                # limit
                self.timeLeftNotification(
                    notifUrgency,
                    max(int(pTimeValues[cons.TK_CTRL_LEFT]), 0),
                    max(int(pTimeValues[cons.TK_CTRL_LEFTD]), 0),
                    pTimeValues[cons.TK_CTRL_LIMITD],
                )

        log.log(
            cons.TK_LOG_LEVEL_DEBUG,
            f"time left, tlrow: {pTimeValues[cons.TK_CTRL_LEFT]}, tleftd: {pTimeValues[cons.TK_CTRL_LEFTD]}, "
            f"tlimd: {pTimeValues[cons.TK_CTRL_LIMITD]}, notification lvl: {self._notificationLvl}, "
            f"priority: {notifUrgency}, force: {pForce}",
        )
        log.log(cons.TK_LOG_LEVEL_EXTRA_DEBUG, "finish processTimeLeft")

    def processTimeLimits(self, pTimeLimits: dict[str, Any]) -> None:
        """Enable sending out the limits config.

        Args:
            pTimeLimits: Dictionary containing time limits configuration.
        """
        # dbus dict for holding days
        timeLimits: dbus.Dictionary = dbus.Dictionary(signature="sv")

        # convert this all to dbus
        for rKey, rValue in pTimeLimits.items():
            # weekly & monthly limits are set differently
            if rKey in (cons.TK_CTRL_LIMITW, cons.TK_CTRL_LIMITM):
                # this is to comply with standard limits structure
                timeLimits[rKey] = dbus.Dictionary(signature="sv")
                timeLimits[rKey][rKey] = dbus.Int32(rValue)
            # PlayTime flags
            elif rKey in (cons.TK_CTRL_PTTLO, cons.TK_CTRL_PTAUH, cons.TK_CTRL_PTTLE):
                # this is to comply with standard limits structure
                timeLimits[rKey] = dbus.Dictionary(signature="sv")
                timeLimits[rKey][rKey] = dbus.Int32(rValue)
            # PlayTime lists
            elif rKey in (cons.TK_CTRL_PTLMT, cons.TK_CTRL_PTLST):
                # dbus dict for holding days, limits and activities
                timeLimits[rKey] = dbus.Dictionary(signature="sv")
                timeLimits[rKey][rKey] = dbus.Array(signature="av")
                # fill in limits or activities (both have 2 node arrays)
                for rSubValue in rValue:
                    timeLimits[rKey][rKey].append(
                        dbus.Array(
                            [rSubValue[0], rSubValue[1]],
                            signature=("i" if rKey == cons.TK_CTRL_PTLMT else "s"),
                        )
                    )
            else:
                # dbus dict for holding limits and intervals
                timeLimits[rKey] = dbus.Dictionary(signature="sv")
                timeLimits[rKey][cons.TK_CTRL_LIMITD] = rValue[cons.TK_CTRL_LIMITD]
                # dbus list for holding intervals
                timeLimits[rKey][cons.TK_CTRL_INT] = dbus.Array(signature="av")
                # set up dbus dict
                for rLimit in rValue[cons.TK_CTRL_INT]:
                    # add intervals
                    timeLimits[rKey][cons.TK_CTRL_INT].append(
                        dbus.Array([rLimit[0], rLimit[1], rLimit[2]], signature="i")
                    )

        if log.isDebugEnabled(cons.TK_LOG_LEVEL_EXTRA_DEBUG):
            log.log(cons.TK_LOG_LEVEL_EXTRA_DEBUG, f"TLDB: {timeLimits}")

        # process
        self.timeLimits(cons.TK_PRIO_LOW, timeLimits)

    def processEmergencyNotification(self, pFinalNotificationType: str, pCountdown: int) -> None:
        """Emergency notification call wrapper.

        Args:
            pFinalNotificationType: Type of final notification (logout, lock, etc.).
            pCountdown: Seconds until action is taken.
        """
        # forward to dbus
        self.timeCriticalNotification(pFinalNotificationType, cons.TK_PRIO_CRITICAL, pCountdown)

    def procesSessionAttributes(self, pWhat: str, pKey: str) -> None:
        """Session attribute verification wrapper.

        Args:
            pWhat: What attribute to verify.
            pKey: Key for the attribute.
        """
        # forward to dbus
        self.sessionAttributeVerification(pWhat, pKey)

    # --------------- DBUS / communication methods (verification, user session states) --------------- #

    @dbus.service.signal(cons.TK_DBUS_USER_SESSION_ATTRIBUTE_INTERFACE, signature="ss")
    def sessionAttributeVerification(self, pWhat: str, pKey: str) -> None:
        """Send session attribute verification signal.

        Args:
            pWhat: What attribute to verify.
            pKey: Key for the attribute.
        """
        pass

    # --------------- DBUS / communication methods (limits, config) --------------- #

    @dbus.service.signal(cons.TK_DBUS_USER_LIMITS_INTERFACE, signature="sa{si}")
    def timeLeft(self, pPriority: str, pTimeLeft: dbus.Dictionary) -> None:
        """Send time left signal.

        Args:
            pPriority: Priority level of the notification.
            pTimeLeft: Dictionary containing time left values.
        """
        pass

    @dbus.service.signal(cons.TK_DBUS_USER_LIMITS_INTERFACE, signature="sa{sa{sv}}")
    def timeLimits(self, pPriority: str, pTimeLimits: dbus.Dictionary) -> None:
        """Send time limits signal.

        Args:
            pPriority: Priority level of the notification.
            pTimeLimits: Dictionary containing time limits configuration.
        """
        pass

    # --------------- DBUS / communication methods (notifications) --------------- #

    @dbus.service.signal(cons.TK_DBUS_USER_NOTIF_INTERFACE, signature="siii")
    def timeLeftNotification(
        self,
        pPriority: str,
        pTimeLeftTotal: int,
        pTimeLeftToday: int,
        pTimeLimitToday: int,
    ) -> None:
        """Send time left notification signal.

        Args:
            pPriority: Priority level of the notification.
            pTimeLeftTotal: Total time left in seconds.
            pTimeLeftToday: Time left today in seconds.
            pTimeLimitToday: Time limit for today in seconds.
        """
        log.log(cons.TK_LOG_LEVEL_DEBUG, f"sending tln: {pTimeLeftTotal}")
        # You have %s to use continously, including %s ouf of %s today

    @dbus.service.signal(cons.TK_DBUS_USER_NOTIF_INTERFACE, signature="ssi")
    def timeCriticalNotification(
        self,
        pFinalNotificationType: str,
        pPriority: str,
        pSecondsLeft: int,
    ) -> None:
        """Send critical time notification signal.

        Args:
            pFinalNotificationType: Type of final notification.
            pPriority: Priority level of the notification.
            pSecondsLeft: Seconds left until action.
        """
        log.log(
            cons.TK_LOG_LEVEL_DEBUG,
            f"sending tcn: {pFinalNotificationType}, {pSecondsLeft}",
        )
        # Your time is up, you will be forcibly logged / locked / suspended / shutdown out in %i seconds!

    @dbus.service.signal(cons.TK_DBUS_USER_NOTIF_INTERFACE, signature="s")
    def timeNoLimitNotification(self, pPriority: str) -> None:
        """Send no limit notification signal.

        Args:
            pPriority: Priority level of the notification.
        """
        log.log(cons.TK_LOG_LEVEL_DEBUG, "sending ntln")
        # Congratulations, your time is not limited today

    @dbus.service.signal(cons.TK_DBUS_USER_NOTIF_INTERFACE, signature="s")
    def timeLeftChangedNotification(self, pPriority: str) -> None:
        """Send time left changed notification signal.

        Args:
            pPriority: Priority level of the notification.
        """
        log.log(cons.TK_LOG_LEVEL_DEBUG, "sending tlcn")
        # Limits have changed and applied

    @dbus.service.signal(cons.TK_DBUS_USER_NOTIF_INTERFACE, signature="s")
    def timeConfigurationChangedNotification(self, pPriority: str) -> None:
        """Send configuration changed notification signal.

        Args:
            pPriority: Priority level of the notification.
        """
        log.log(cons.TK_LOG_LEVEL_DEBUG, "sending tccn")
        # Configuration has changed, new limits may have been applied
