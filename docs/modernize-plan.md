# Timekpr-Next Modernization Plan

**Date:** January 9, 2025
**Version:** 1.1
**Status:** Draft for Review

---

## Executive Summary

This document provides a detailed, actionable modernization plan for the timekpr-next project. The plan follows an **organic modernization approach** rather than a complete rewrite, as recommended in the initial analysis. The goal is to improve code quality, maintainability, and separation of concerns while keeping existing functionality intact.

### Key Principles

1. **Clear separation of concerns** - Each module, class, and function has a well-defined unique purpose
2. **Preserve existing functionality** - No regressions; all features continue to work
3. **Simplicity and maintainability** - Code should be easy to understand and modify
4. **Test-driven development** - Write tests before or alongside code changes
5. **Incremental progress** - Small, reviewable changes that can be merged frequently

---

## Current Architecture Overview

```mermaid
graph TD
    subgraph Server - timekprd
        DAEMON[daemon.py<br/>D-Bus Interface]
        USERDATA[userdata.py<br/>User Management]
        CONFIG_PROC[configprocessor.py<br/>Config Processing]
        PLAYTIME[playtime.py<br/>PlayTime Config]
    end

    subgraph Client
        ADMIN_GUI[admingui.py<br/>Admin Interface]
        CLIENT_GUI[clientgui.py<br/>User Tray]
        DBUS_CLIENT[administration.py<br/>D-Bus Client]
    end

    subgraph Common
        CONSTANTS[constants.py<br/>Constants and Types]
        LOG[log.py<br/>Custom Logging]
        UTILS_CONFIG[config.py<br/>Config Utilities]
        MISC[misc.py<br/>Misc Utilities]
    end

    DAEMON --> USERDATA
    DAEMON --> CONFIG_PROC
    DAEMON --> PLAYTIME
    DAEMON --> CONSTANTS
    DAEMON --> LOG

    ADMIN_GUI --> DBUS_CLIENT
    ADMIN_GUI --> CONSTANTS
    ADMIN_GUI --> LOG

    CLIENT_GUI --> CONSTANTS
    CLIENT_GUI --> LOG

    DBUS_CLIENT --> CONSTANTS
    DBUS_CLIENT --> LOG
```

### Current Issues Identified

| Issue | Impact | Location |
|-------|--------|----------|
| No type hints | High | All files |
| Legacy D-Bus library dbus-python | High | server/interface/dbus/, client/interface/dbus/ |
| Custom logging module | Medium | common/log/log.py |
| Deeply nested dictionaries for data | Medium | server/user/userdata.py |
| Hungarian notation naming | Low | All files |
| % string formatting | Low | All files |
| GTK3 with Glade deprecated | Medium | client/gui/, resource/client/forms/ |

---

## Modernization Milestones

### Milestone 0: Foundation and Testing Infrastructure

**Goal:** Establish testing infrastructure and baseline metrics before making changes.

#### Tasks

- [ ] **M0.1** Create comprehensive test suite structure
  - Create `tests/` directory with `unit/`, `integration/`, `fixtures/` subdirectories
  - Set up pytest configuration in `pyproject.toml`
  - Add pytest-cov for coverage reporting

- [ ] **M0.2** Add architecture enforcement tests
  - Test that `server/` does not import from `client/`
  - Test that `client/` does not import from `server/`
  - Test that both only import from `common/`

- [ ] **M0.3** Create mock infrastructure for D-Bus testing
  - Mock D-Bus connections for unit tests
  - Create fixtures for common test scenarios

- [ ] **M0.4** Update Python requirement to 3.12+
  - Update `pyproject.toml` requires-python to `>= 3.12`
  - Update `ruff.toml` target-version to `py312`
  - This enables dbus-fast compatibility (requires 3.10+) plus additional benefits:
    - **PEP 695** - Cleaner type parameter syntax for generics
    - **PEP 701** - More flexible f-strings in grammar
    - **PEP 692** - TypedDict for `**kwargs` annotation
    - **PEP 698** - `typing.override()` decorator for explicit overrides
    - **asyncio performance** - 75% speed improvement in benchmarks (benefits dbus-fast)
    - **isinstance() speedup** - 2-20x faster for runtime-checkable protocols
    - **Improved error messages** - Better "Did you mean..." suggestions

- [ ] **M0.5** Enable Pyright type checking incrementally
  - Change `typeCheckingMode` from `off` to `basic` in `pyproject.toml`
  - Add `# type: ignore` comments where needed initially
  - Create a baseline of type errors to track progress

#### Deliverables

- Working test suite with at least 10 tests
- Architecture tests passing
- CI pipeline running tests on every commit
- Python 3.12+ requirement documented

---

### Milestone 1: Type Hints and Data Structures

**Goal:** Add type hints to core modules and introduce dataclasses for structured data.

#### Tasks

- [ ] **M1.1** Define core data models using dataclasses
  - Create `common/models/` directory
  - Define `UserData` dataclass to replace nested dictionaries
  - Define `UserConfig` dataclass for user configuration
  - Define `TimeLimit` dataclass for time limit structures
  - Define `PlayTimeConfig` dataclass

```python
# Example: common/models/user.py
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

@dataclass
class TimeLimit:
    day: int = 0
    week: int = 0
    month: int = 0

@dataclass
class UserData:
    uid: int
    username: str
    user_path: str
    time_spent: TimeLimit = field(default_factory=TimeLimit)
    time_limit: TimeLimit = field(default_factory=TimeLimit)
    is_active: bool = False
    last_activity: Optional[datetime] = None
```

- [ ] **M1.2** Add type hints to `common/constants/constants.py`
  - Type all constants with appropriate types
  - Use `Final` from typing for immutable constants
  - Create TypedDict definitions for D-Bus return types

- [ ] **M1.3** Add type hints to `common/utils/` modules
  - Type `config.py` functions and classes
  - Type `misc.py` utility functions
  - Type `notifications.py`

- [ ] **M1.4** Add type hints to `common/log/log.py`
  - Type all functions
  - Prepare for migration to standard logging

- [ ] **M1.5** Add type hints to server modules
  - Type `server/user/userdata.py`
  - Type `server/config/configprocessor.py`
  - Type `server/interface/dbus/daemon.py`

- [ ] **M1.6** Add type hints to client modules
  - Type `client/interface/dbus/administration.py`
  - Type `client/gui/admingui.py`
  - Type `client/gui/clientgui.py`

#### Deliverables

- All core modules have type hints
- Pyright passes with `basic` mode
- Dataclasses defined for all major data structures
- Tests for dataclass serialization/deserialization

---

### Milestone 2: Logging Modernization

**Goal:** Replace custom logging with Python's standard logging module, integrated with systemd journal.

#### Tasks

- [ ] **M2.1** Create new logging module using standard library
  - Create `common/log/logger.py` with standard logging setup
  - Support systemd journal handler when available
  - Support file handler for non-systemd environments
  - Maintain backward-compatible API initially

```python
# Example: common/log/logger.py
import logging
import sys
from typing import Optional

def setup_logging(
    name: str,
    level: int = logging.INFO,
    log_file: Optional[str] = None,
) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Console handler for development
    if sys.stderr.isatty():
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    else:
        # Systemd journal or file
        try:
            from systemd.journal import JournalHandler
            handler = JournalHandler()
        except ImportError:
            handler = logging.StreamHandler()
        formatter = logging.Formatter('%(levelname)s - %(message)s')

    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger
```

- [ ] **M2.2** Create adapter for backward compatibility
  - Create wrapper that maps old API to new logging
  - `log.log(level, message)` -> `logger.log(level, message)`
  - Deprecation warnings for old API

- [ ] **M2.3** Migrate server to new logging
  - Update `server/timekprd.py`
  - Update `server/interface/dbus/daemon.py`
  - Update `server/user/userdata.py`

- [ ] **M2.4** Migrate client to new logging
  - Update `client/gui/admingui.py`
  - Update `client/gui/clientgui.py`
  - Update `client/interface/dbus/administration.py`

- [ ] **M2.5** Remove old logging module
  - Remove `common/log/log.py` after full migration
  - Update all imports

#### Deliverables

- Standard logging module in use
- Systemd journal integration working
- Log rotation handled by logrotate (existing)
- Tests for logging configuration

---

### Milestone 3: D-Bus Modernization

**Goal:** Migrate from `dbus-python` to `dbus-fast` for modern async D-Bus support.

**Note:** This is the highest-effort milestone and should be approached carefully.

#### Tasks

- [ ] **M3.1** Add dbus-fast as dependency
  - Add to system dependencies documentation
  - Available as `python3-dbus-fast` in Debian
  - Update installation instructions

- [ ] **M3.2** Create D-Bus interface abstraction layer
  - Create `common/dbus/` directory
  - Define abstract interfaces for D-Bus operations
  - This allows gradual migration and testing

```python
# Example: common/dbus/interfaces.py
from abc import ABC, abstractmethod
from typing import Tuple

class TimekprDBusInterface(ABC):
    @abstractmethod
    async def get_user_information(self, username: str) -> Tuple[bool, str]:
        pass

    @abstractmethod
    async def set_user_time_left(
        self,
        username: str,
        time_override: int,
        time_override_week: int,
        time_override_month: int,
    ) -> Tuple[bool, str]:
        pass
```

- [ ] **M3.3** Implement server D-Bus interface with dbus-fast
  - Create `server/interface/dbus_fast/daemon.py`
  - Implement all existing D-Bus methods
  - Use async/await patterns
  - Integrate with GLib main loop

```python
# Example: server/interface/dbus_fast/daemon.py
from dbus_fast.aio import MessageBus
from dbus_fast.service import ServiceInterface, method

class TimekprDaemonService(ServiceInterface):
    def __init__(self, name: str):
        super().__init__(name)
        self._user_manager = None

    @method()
    async def get_user_information(self, username: str) -> 'bs':
        # Implementation
        pass
```

- [ ] **M3.4** Implement client D-Bus connector with dbus-fast
  - Create `client/interface/dbus_fast/administration.py`
  - Implement async client methods
  - Handle connection errors gracefully

- [ ] **M3.5** Create migration path
  - Feature flag to switch between old and new D-Bus
  - Environment variable `TIMEKPR_USE_DBUS_FAST=1`
  - Parallel testing period

- [ ] **M3.6** Complete migration
  - Remove old dbus-python implementation
  - Update all imports
  - Update documentation

#### Deliverables

- dbus-fast implementation complete
- All D-Bus methods working with new library
- Async patterns in use where beneficial
- Tests for D-Bus interface

---

### Milestone 4: Code Quality and Naming

**Goal:** Improve code quality with modern Python conventions.

#### Tasks

- [ ] **M4.1** Convert string formatting to f-strings
  - Use automated tool: `ruff check --select UP031 --fix`
  - Review and test changes
  - This is low-risk and can be done early

- [ ] **M4.2** Adopt PEP 8 naming conventions (gradual)
  - Create naming convention guide
  - Start with new code only
  - Optionally rename in phases:
    1. Private methods first
    2. Public methods with deprecation warnings
    3. Full migration

- [ ] **M4.3** Improve module organization
  - Split large files (daemon.py is 1770 lines)
  - Create focused modules:
    - `server/interface/dbus/user_methods.py`
    - `server/interface/dbus/admin_methods.py`
    - `server/interface/dbus/config_methods.py`

- [ ] **M4.4** Add docstrings
  - Add module-level docstrings
  - Add class docstrings
  - Add function docstrings for public API
  - Use Google or NumPy docstring style

- [ ] **M4.5** Create public API definitions
  - Add `__all__` to all modules
  - Define clear public interfaces
  - Document in `common/__init__.py`

#### Deliverables

- f-strings throughout codebase
- Improved module organization
- Comprehensive docstrings
- Clear public API definitions

---

### Milestone 5: GTK4 Migration (Future)

**Goal:** Migrate from GTK3 to GTK4 for long-term maintainability.

**Note:** This is a significant undertaking and should be planned as a separate project phase. GTK4 has many breaking changes.

#### Pre-requisites

- All previous milestones complete
- Comprehensive test coverage for GUI
- Understanding of GTK4 migration guide

#### High-Level Tasks

- [ ] **M5.1** Audit current GTK3 usage
  - List all widgets used
  - Identify deprecated APIs
  - Document Glade file structure

- [ ] **M5.2** Plan UI file migration
  - Glade is deprecated in GTK4
  - Options: Blueprint, programmatic UI, or GTK4 UI XML
  - Evaluate each approach

- [ ] **M5.3** Create GTK4 branch
  - Separate development branch
  - Parallel maintenance during transition

- [ ] **M5.4** Migrate widgets
  - Use `gtk4-builder-tool simplify --3to4` for UI files
  - Update widget APIs per migration guide
  - Replace event signals with event controllers

- [ ] **M5.5** Update AppIndicator handling
  - Research GTK4-compatible tray icon solutions
  - May require libayatana-appindicator3 or alternatives

#### Deliverables

- GTK4-based GUI
- Updated UI files (Blueprint or XML)
- Modern widget usage
- Maintained feature parity

---

## Implementation Guidelines

### Test-Driven Development Process

1. **Before changing any code:**
   - Write a test that exercises the current behavior
   - Ensure the test passes with existing code

2. **Make the change:**
   - Implement the modernization
   - Keep changes small and focused

3. **Verify:**
   - Run the test suite
   - Ensure no regressions

### Code Review Checklist

- [ ] Type hints added for all new/modified functions
- [ ] Tests added or updated
- [ ] Docstrings present
- [ ] No new linting errors (`just validate`)
- [ ] Backward compatibility maintained (or documented breaking change)

### Branching Strategy

```
main
  └── modernize/milestone-0
        └── modernize/m0.1-test-infrastructure
        └── modernize/m0.2-architecture-tests
        └── ...
  └── modernize/milestone-1
        └── modernize/m1.1-dataclasses
        └── ...
```

---

## Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| D-Bus migration breaks functionality | Medium | High | Feature flag, parallel testing, comprehensive tests |
| GTK4 migration too complex | High | Medium | Defer to separate phase, maintain GTK3 support |
| Type hints reveal hidden bugs | Medium | Low | Good - finding bugs is the goal |
| Breaking Debian packaging | Low | High | Test packaging after each milestone |

---

## Success Metrics

1. **Code Quality**
   - Pyright passes with `basic` mode (Milestone 1)
   - Test coverage > 60% (Milestone 0)
   - All public APIs documented (Milestone 4)

2. **Maintainability**
   - Clear module boundaries enforced by tests
   - Dataclasses for all data structures
   - Standard logging in use

3. **Functionality**
   - All existing features work
   - No user-visible regressions
   - Debian package builds successfully

---

## Web Sources Used

1. **dbus-fast PyPI:** https://pypi.org/project/dbus-fast/ - Version 3.1.2, Python 3.10+, Production/Stable
2. **GTK4 Migration Guide:** https://docs.gtk.org/gtk4/migrating-3to4.html - Comprehensive migration documentation
3. **PyGObject Documentation:** https://pygobject.gnome.org/ - Python 3.9+ support, GTK3 and GTK4
4. **structlog Best Practices:** https://www.structlog.org/en/stable/logging-best-practices.html - Logging patterns
5. **Debian python3-dbus-fast:** https://packages.debian.org/stable/python3-dbus-fast - Available in Debian

---

## Appendix: File Impact Analysis

### High-Impact Files (Prioritize for Modernization)

| File | Lines | Changes Needed |
|------|-------|----------------|
| `server/interface/dbus/daemon.py` | ~1770 | Type hints, D-Bus migration, split into modules |
| `server/user/userdata.py` | ~1274 | Type hints, dataclasses, refactor nested dicts |
| `common/constants/constants.py` | ~507 | Type hints, Final annotations |
| `common/log/log.py` | ~120 | Replace with standard logging |
| `client/gui/admingui.py` | ~1000+ | Type hints, GTK4 (future) |

### Low-Risk Quick Wins

1. **f-string conversion** - Automated, low risk
2. **Type hints in constants.py** - No behavior change
3. **Architecture tests** - No code changes, just tests
4. **Docstrings** - Documentation only

---

## Conclusion

This modernization plan provides a structured, incremental approach to improving the timekpr-next codebase. By following the milestones in order, the project can achieve significant improvements in code quality and maintainability while minimizing risk to existing functionality.

The most critical changes are:
1. **Python 3.12+ requirement** (enables dbus-fast plus modern type syntax and performance improvements)
2. **Type hints and dataclasses** (improves maintainability)
3. **D-Bus modernization** (highest impact, highest effort)

GTK4 migration is recommended as a future phase after the core modernization is complete.
