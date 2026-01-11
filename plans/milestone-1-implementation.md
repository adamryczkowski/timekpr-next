# Milestone 1: Type Hints and Data Structures - Implementation Plan

**Date:** January 9, 2025
**Status:** Ready for Implementation
**Milestone:** 1 of 5 from `docs/modernize-plan.md`

---

## Overview

This plan details the implementation of Milestone 1: Type Hints and Data Structures. The goal is to add type hints to core modules and introduce dataclasses for structured data.

## Web Research Sources Used

1. **Python 3.12 typing documentation:** <https://docs.python.org/3.12/library/typing.html>
2. **Python 3.12 dataclasses documentation:** <https://docs.python.org/3.12/library/dataclasses.html>
3. **typing.Final documentation:** <https://docs.python.org/3.12/library/typing.html#typing.Final>

## Key Findings from Research

### Python 3.12 Type Hints Best Practices

1. **`Final` annotation** - Use `Final` from typing for immutable constants:

   ```python
   from typing import Final
   TK_VERSION: Final = "0.5.8"
   TK_LOG_LEVEL_INFO: Final[int] = 1
   ```

2. **`@override` decorator** (PEP 698) - Use for explicit method overrides:

   ```python
   from typing import override

   class Child(Parent):
       @override
       def method(self) -> None:
           ...
   ```

3. **`TypedDict`** - Use for dictionary structures with known keys:

   ```python
   from typing import TypedDict

   class HourConfig(TypedDict):
       STARTMIN: int
       ENDMIN: int
       UACC: bool
   ```

4. **Dataclasses with `slots=True`** - For memory efficiency:

   ```python
   @dataclass(slots=True)
   class TimeLimit:
       day: int = 0
       week: int = 0
       month: int = 0
   ```

5. **`field(default_factory=...)`** - For mutable default values:

   ```python
   @dataclass
   class UserData:
       activities: list[str] = field(default_factory=list)
   ```

---

## Implementation Steps

### Phase 1: Create Data Models (M1.1)

#### Step 1.1: Create common/models/ directory structure

```text
common/models/
├── __init__.py
├── time.py      # TimeLimit dataclass
├── user.py      # UserData, UserSession dataclasses
├── config.py    # UserConfig, TimekprConfig dataclasses
├── playtime.py  # PlayTimeConfig, PlayTimeActivity dataclasses
└── types.py     # TypedDict definitions for D-Bus return types
```

#### Step 1.2: Define TimeLimit dataclass (common/models/time.py)

```python
"""Time limit data structures for timekpr-next."""

from dataclasses import dataclass
from typing import Final

# Maximum limits in seconds
SECONDS_PER_DAY: Final[int] = 86400
SECONDS_PER_WEEK: Final[int] = SECONDS_PER_DAY * 7
SECONDS_PER_MONTH: Final[int] = SECONDS_PER_DAY * 31


@dataclass(slots=True)
class TimeLimit:
    """Represents time limits for a user."""

    day: int = 0
    week: int = 0
    month: int = 0

    def is_unlimited(self) -> bool:
        """Check if all limits are at maximum (effectively unlimited)."""
        return (
            self.day >= SECONDS_PER_DAY
            and self.week >= SECONDS_PER_WEEK
            and self.month >= SECONDS_PER_MONTH
        )
```

#### Step 1.3: Define UserData dataclass (common/models/user.py)

```python
"""User data structures for timekpr-next."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from timekpr.common.models.time import TimeLimit


@dataclass(slots=True)
class UserData:
    """Contains all runtime data for a timekpr user."""

    uid: int
    username: str
    user_path: str
    time_spent: TimeLimit = field(default_factory=TimeLimit)
    time_limit: TimeLimit = field(default_factory=TimeLimit)
    is_active: bool = False
    is_screen_locked: bool = False
    last_activity: Optional[datetime] = None
    last_check: Optional[datetime] = None
    last_save: Optional[datetime] = None
```

#### Step 1.4: Define UserConfig dataclass (common/models/config.py)

```python
"""Configuration data structures for timekpr-next."""

from dataclasses import dataclass, field
from typing import TypedDict


class HourConfig(TypedDict):
    """Configuration for a single hour."""

    STARTMIN: int
    ENDMIN: int
    UACC: bool  # Unaccounted


@dataclass(slots=True)
class UserConfig:
    """User configuration settings."""

    allowed_weekdays: list[str] = field(default_factory=lambda: ["1", "2", "3", "4", "5", "6", "7"])
    limits_per_weekday: list[int] = field(default_factory=lambda: [86400] * 7)
    limit_per_week: int = 604800  # 7 * 86400
    limit_per_month: int = 2678400  # 31 * 86400
    track_inactive: bool = False
    hide_tray_icon: bool = False
    lockout_type: str = "terminate"
    wakeup_hour_interval: list[str] = field(default_factory=lambda: ["0", "23"])
```

#### Step 1.5: Define PlayTimeConfig dataclass (common/models/playtime.py)

```python
"""PlayTime configuration data structures for timekpr-next."""

from dataclasses import dataclass, field


@dataclass(slots=True)
class PlayTimeActivity:
    """Represents a PlayTime activity/process to monitor."""

    process_mask: str
    description: str = ""


@dataclass(slots=True)
class PlayTimeConfig:
    """PlayTime configuration for a user."""

    enabled: bool = False
    limit_override_enabled: bool = False
    unaccounted_intervals_enabled: bool = True
    allowed_weekdays: list[str] = field(default_factory=lambda: ["1", "2", "3", "4", "5", "6", "7"])
    limits_per_weekday: list[int] = field(default_factory=lambda: [0] * 7)
    activities: list[PlayTimeActivity] = field(default_factory=list)
```

#### Step 1.6: Define TypedDict for D-Bus return types (common/models/types.py)

```python
"""Type definitions for D-Bus interfaces."""

from typing import TypedDict


class DBusUserInfo(TypedDict):
    """D-Bus return type for user information."""

    success: bool
    message: str


class DBusTimeInfo(TypedDict):
    """D-Bus return type for time information."""

    time_left_day: int
    time_left_week: int
    time_left_month: int
    time_spent_day: int
    time_spent_week: int
    time_spent_month: int
```

---

### Phase 2: Add Type Hints to Constants (M1.2)

#### Step 2.1: Update common/constants/constants.py

Add `Final` annotations to all constants. Example transformation:

**Before:**

```python
TK_VERSION = "0.5.8"
TK_DEV_ACTIVE = False
TK_LOG_LEVEL_INFO = 1
```

**After:**

```python
from typing import Final

TK_VERSION: Final[str] = "0.5.8"
TK_DEV_ACTIVE: Final[bool] = False
TK_LOG_LEVEL_INFO: Final[int] = 1
```

**Note:** The `TK_PRIO_CONF` dictionary uses `dbus.Byte` which requires special handling. We will add type hints but may need to use `# type: ignore` for dbus-specific types until dbus-fast migration.

---

### Phase 3: Add Type Hints to Utils (M1.3)

#### Step 3.1: common/utils/misc.py

Key functions to type:

```python
def whoami() -> str: ...
def getNormalizedUserNames(pUID: int | None = None, pUser: Any = None) -> tuple[str | None, str]: ...
def measureTimeElapsed(pStart: bool = False, pStop: bool = False, pResult: bool = False) -> float: ...
def checkAndSetRunning(pAppName: str, pUserName: str = "") -> bool: ...
def findHourStartEndMinutes(pStr: str) -> tuple[int | None, int | None, int | None, bool | None]: ...
def splitConfigValueNameParam(pStr: str) -> tuple[str | None, str | None]: ...
```

#### Step 3.2: common/utils/config.py

Key classes and functions to type:

```python
class timekprConfig:
    def __init__(self) -> None: ...
    def loadMainConfiguration(self) -> bool: ...
    def getTimekprVersion(self) -> str: ...
    def getTimekprLogLevel(self) -> int: ...
    # ... etc

class timekprUserConfig:
    def __init__(self, pDirectory: str, pUserName: str) -> None: ...
    def loadUserConfiguration(self, pValidateOnly: bool = False) -> bool: ...
    # ... etc
```

#### Step 3.3: common/utils/notifications.py

Add type hints to notification manager class.

---

### Phase 4: Add Type Hints to Logging (M1.4)

#### Step 4.1: common/log/log.py

```python
def setLogging(pLogLevel: int, pLogDir: str, pWho: int, pUserName: str) -> None: ...
def isLoggingActive() -> bool: ...
def isDebugEnabled(pDebugLevel: int = cons.TK_LOG_LEVEL_DEBUG) -> bool | None: ...
def getLogLevel() -> int: ...
def setLogLevel(pLvl: int) -> None: ...
def log(pLvl: int, pText: str) -> None: ...
def autoFlushLogFile() -> None: ...
def flushLogFile() -> None: ...
```

---

### Phase 5: Add Type Hints to Server Modules (M1.5)

#### Step 5.1: server/user/userdata.py

The `timekprUser` class is the main focus. Key methods:

```python
class timekprUser:
    def __init__(
        self,
        pBusName: str,
        pUserId: int,
        pUserName: str,
        pUserPath: str,
        pTimekprConfig: timekprConfig,
        pPlayTimeConfig: Any,  # Will be typed after playtime module
    ) -> None: ...

    def refreshTimekprRuntimeVariables(self) -> None: ...
    def _initUserLimits(self) -> dict[str, Any]: ...
```

#### Step 5.2: server/config/configprocessor.py

Add type hints to configuration processor.

#### Step 5.3: server/interface/dbus/daemon.py

This is a large file (~1770 lines). Focus on:

- D-Bus method signatures
- Return types using TypedDict definitions
- Parameter types

---

### Phase 6: Add Type Hints to Client Modules (M1.6)

#### Step 6.1: client/interface/dbus/administration.py

D-Bus client methods.

#### Step 6.2: client/gui/admingui.py

GTK GUI class - focus on public methods.

#### Step 6.3: client/gui/clientgui.py

Client tray GUI - focus on public methods.

---

### Phase 7: Testing and Validation

#### Step 7.1: Create tests/ directory structure

```text
tests/
├── __init__.py
├── conftest.py           # pytest fixtures
├── unit/
│   ├── __init__.py
│   ├── test_models.py    # Tests for dataclasses
│   └── test_utils.py     # Tests for utility functions
└── integration/
    └── __init__.py
```

#### Step 7.2: Write dataclass tests

```python
# tests/unit/test_models.py
import pytest
from timekpr.common.models.time import TimeLimit, SECONDS_PER_DAY
from timekpr.common.models.user import UserData


class TestTimeLimit:
    def test_default_values(self) -> None:
        limit = TimeLimit()
        assert limit.day == 0
        assert limit.week == 0
        assert limit.month == 0

    def test_is_unlimited(self) -> None:
        limit = TimeLimit(day=SECONDS_PER_DAY, week=604800, month=2678400)
        assert limit.is_unlimited()


class TestUserData:
    def test_default_values(self) -> None:
        user = UserData(uid=1000, username="testuser", user_path="/user/1000")
        assert user.uid == 1000
        assert user.is_active is False
        assert isinstance(user.time_spent, TimeLimit)
```

---

### Phase 8: Configuration Updates

#### Step 8.1: Update pyproject.toml

```toml
[project]
requires-python = ">= 3.12"

[tool.pyright]
typeCheckingMode = "basic"
```

#### Step 8.2: Update ruff.toml

```toml
target-version = "py312"
```

---

## File Changes Summary

| File | Change Type | Description |
|------|-------------|-------------|
| `common/models/__init__.py` | New | Package init with exports |
| `common/models/time.py` | New | TimeLimit dataclass |
| `common/models/user.py` | New | UserData dataclass |
| `common/models/config.py` | New | UserConfig dataclass |
| `common/models/playtime.py` | New | PlayTimeConfig dataclass |
| `common/models/types.py` | New | TypedDict definitions |
| `common/constants/constants.py` | Modified | Add Final annotations |
| `common/utils/misc.py` | Modified | Add type hints |
| `common/utils/config.py` | Modified | Add type hints |
| `common/utils/notifications.py` | Modified | Add type hints |
| `common/log/log.py` | Modified | Add type hints |
| `server/user/userdata.py` | Modified | Add type hints |
| `server/config/configprocessor.py` | Modified | Add type hints |
| `server/interface/dbus/daemon.py` | Modified | Add type hints |
| `client/interface/dbus/administration.py` | Modified | Add type hints |
| `client/gui/admingui.py` | Modified | Add type hints |
| `client/gui/clientgui.py` | Modified | Add type hints |
| `tests/` | New | Test directory structure |
| `pyproject.toml` | Modified | Update Python version, Pyright mode |
| `ruff.toml` | Modified | Update target-version |

---

## Version Bump

**Current:** 0.5.8
**New:** 0.6.0

Rationale: This is a significant feature addition (type hints and dataclasses) that improves code quality without breaking existing functionality. A minor version bump is appropriate.

---

## Commit Message Template

```text
feat(types): add type hints and dataclasses for Milestone 1

- Create common/models/ package with dataclasses:
  - TimeLimit: time limit structure
  - UserData: user runtime data
  - UserConfig: user configuration
  - PlayTimeConfig: PlayTime settings
  - TypedDict definitions for D-Bus types

- Add type hints to core modules:
  - common/constants/constants.py (Final annotations)
  - common/utils/ (misc.py, config.py, notifications.py)
  - common/log/log.py
  - server/ modules (userdata.py, configprocessor.py, daemon.py)
  - client/ modules (administration.py, admingui.py, clientgui.py)

- Update configuration:
  - Bump Python requirement to 3.12+
  - Enable Pyright basic mode
  - Update ruff target-version to py312

- Add tests for dataclass serialization

Part of modernization plan Milestone 1.
```

---

## Risk Mitigation

1. **Type errors in existing code** - Use `# type: ignore` comments sparingly where needed
2. **D-Bus types** - The `dbus` library has poor type stubs; use `Any` or `# type: ignore` as needed
3. **GTK types** - PyGObject has incomplete type stubs; focus on function signatures

---

## Success Criteria

- [ ] All new dataclasses defined and exported
- [ ] Pyright passes with `basic` mode (may have some ignored errors)
- [ ] `just validate` passes
- [ ] Tests for dataclasses pass
- [ ] No runtime regressions
