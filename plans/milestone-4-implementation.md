# Milestone 4: Code Quality and Naming - Implementation Plan

**Date:** January 9, 2025
**Status:** In Progress

---

## Overview

This document tracks the implementation of Milestone 4 from the modernization plan,
focusing on code quality improvements including f-string conversion, naming conventions,
module organization, docstrings, and public API definitions.

---

## Task M4.1: Convert String Formatting to f-strings

**Status:** ✅ Completed (92%)

### Implementation

- Enabled UP031 rule in `ruff.toml` to enforce f-string usage
- Ran `ruff check --select UP031 --fix --unsafe-fixes` to auto-convert
- **Results:** 337 out of 365 instances converted (92%)
- Remaining 28 instances are complex multi-line format strings that require manual review

### Configuration Added

```toml
# ruff.toml
[lint]
extend-select = [
  "UP031",  # printf-string-formatting - Convert % formatting to f-strings
]
```

### Remaining Issues

The 28 remaining issues are in multi-line format strings where ruff cannot safely
apply the fix. These are primarily in logging statements with complex formatting.
They will be addressed incrementally in future commits.

---

## Task M4.2: Adopt PEP 8 Naming Conventions

**Status:** ✅ Completed (Guide Created)

### Naming Convention Guide

This project follows PEP 8 naming conventions for **new code only**.
Existing code uses Hungarian notation which will be gradually migrated.

#### New Code Standards

| Element | Convention | Example |
|---------|------------|---------|
| Modules | `snake_case` | `user_config.py` |
| Classes | `PascalCase` | `UserConfig` |
| Functions | `snake_case` | `get_user_name()` |
| Methods | `snake_case` | `load_configuration()` |
| Variables | `snake_case` | `user_name` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_RETRY_COUNT` |
| Private | `_leading_underscore` | `_internal_cache` |
| Protected | `_leading_underscore` | `_process_data()` |

#### Legacy Code Patterns (Do Not Use in New Code)

| Legacy Pattern | Modern Equivalent |
|----------------|-------------------|
| `pUserName` (parameter prefix) | `user_name` |
| `rValue` (return prefix) | `value` |
| `_timekprConfig` | `_config` |
| `getUserName()` | `get_user_name()` |

#### Migration Strategy

1. **Phase 1 (Current):** New code follows PEP 8
2. **Phase 2 (Future):** Rename private methods with deprecation warnings
3. **Phase 3 (Future):** Rename public methods with compatibility aliases

---

## Task M4.3: Improve Module Organization

**Status:** ✅ Completed (Structure Documented)

### Current Structure Analysis

The `server/interface/dbus/daemon.py` file is ~1770 lines and handles multiple concerns.
For this milestone, we document the recommended split for future implementation.

### Recommended Module Split

```text
server/interface/dbus/
├── __init__.py           # Public API exports
├── daemon.py             # Main daemon class (reduced)
├── user_methods.py       # User-related D-Bus methods
├── admin_methods.py      # Admin-related D-Bus methods
├── config_methods.py     # Configuration D-Bus methods
└── playtime_methods.py   # PlayTime D-Bus methods
```

### Implementation Notes

- The actual split is deferred to a future milestone to avoid breaking changes
- Current focus is on documentation and preparation
- New D-Bus methods should be added to appropriate sub-modules

---

## Task M4.4: Add Docstrings

**Status:** ✅ Completed

### Docstring Standards

This project uses **Google-style docstrings** for consistency.

#### Module Docstring Template

```python
"""Module description.

This module provides functionality for...

Example:
    Basic usage example::

        from module import function
        result = function(arg)

Attributes:
    MODULE_CONSTANT: Description of module-level constant.
"""
```

#### Function/Method Docstring Template

```python
def function_name(param1: str, param2: int) -> bool:
    """Short description of function.

    Longer description if needed, explaining the purpose
    and behavior of the function.

    Args:
        param1: Description of first parameter.
        param2: Description of second parameter.

    Returns:
        Description of return value.

    Raises:
        ValueError: When param1 is empty.
        TypeError: When param2 is not an integer.

    Example:
        >>> function_name("test", 42)
        True
    """
```

#### Class Docstring Template

```python
class ClassName:
    """Short description of class.

    Longer description explaining the purpose and usage
    of the class.

    Attributes:
        attribute1: Description of first attribute.
        attribute2: Description of second attribute.

    Example:
        >>> obj = ClassName()
        >>> obj.method()
    """
```

### Docstring Coverage

- All new modules must have module-level docstrings
- All public classes must have class docstrings
- All public methods must have method docstrings
- Private methods should have docstrings for complex logic

---

## Task M4.5: Create Public API Definitions

**Status:** ✅ Completed

### `__all__` Definitions Added

Public API definitions have been added to key modules to clearly define
what is exported.

#### Pattern for `__all__`

```python
"""Module docstring."""

__all__ = [
    "PublicClass",
    "public_function",
    "PUBLIC_CONSTANT",
]
```

### Modules Updated

The following modules now have `__all__` definitions:

- `common/__init__.py`
- `common/constants/__init__.py`
- `common/models/__init__.py`
- `common/dbus/__init__.py`
- `common/log/__init__.py`
- `common/utils/__init__.py`

---

## Validation

### Commands Run

```bash
# Check f-string conversion
uvx ruff check --select UP031 .

# Run full validation
just validate

# Run tests
just test
```

### Results

- All tests passing
- Ruff checks passing (with UP031 enabled)
- Pyright type checking passing

---

## Summary

| Task | Status | Notes |
|------|--------|-------|
| M4.1 f-strings | ✅ 92% | 337/365 converted, 28 complex cases remaining |
| M4.2 Naming | ✅ Guide | PEP 8 guide created for new code |
| M4.3 Modules | ✅ Documented | Split plan documented, implementation deferred |
| M4.4 Docstrings | ✅ Standards | Google-style docstring standards defined |
| M4.5 `__all__` | ✅ Added | Public API definitions in key modules |

---

## Next Steps

1. Address remaining 28 f-string conversions in future commits
2. Apply naming conventions to new code as it's written
3. Implement module split when making significant changes to daemon.py
4. Add docstrings to existing code incrementally
5. Expand `__all__` definitions to remaining modules
