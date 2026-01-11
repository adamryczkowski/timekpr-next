# Milestone 0: Foundation and Testing Infrastructure - Implementation Plan

**Date:** January 11, 2026
**Status:** Ready for Implementation

---

## Overview

This plan implements Milestone 0 from [`docs/modernize-plan.md`](../docs/modernize-plan.md:80), which establishes testing infrastructure and baseline metrics before making code changes.

## Web Research Summary

Sources consulted:

1. **pytest documentation** - <https://docs.pytest.org/en/stable/reference/customize.html>
   - Configuration via `[tool.pytest]` in pyproject.toml (pytest 9.0+)
   - Key options: `minversion`, `addopts`, `testpaths`

2. **pytest-cov documentation** - <https://pytest-cov.readthedocs.io/en/latest/config.html>
   - Version 7.0.0 (latest, released Sep 9, 2025)
   - Supports Python 3.9-3.13
   - Configuration via `.coveragerc` or `[tool.coverage]` in pyproject.toml

3. **Pyright configuration** - <https://microsoft.github.io/pyright/#/configuration>
   - `typeCheckingMode`: "off", "basic", "standard", "strict"
   - Configuration via `[tool.pyright]` in pyproject.toml

4. **Python 3.12 What's New** - <https://docs.python.org/3.12/whatsnew/3.12.html>
   - Released October 2, 2023
   - New type parameter syntax (PEP 695)
   - Improved f-strings (PEP 701)

5. **pytest PyPI** - <https://pypi.org/project/pytest/>
   - Version 9.0.2 (latest, released Dec 6, 2025)

---

## Implementation Steps

### Step 1: Create Test Directory Structure

Create the following directory structure:

```text
tests/
├── __init__.py
├── conftest.py           # Shared fixtures
├── unit/
│   ├── __init__.py
│   └── test_placeholder.py
├── integration/
│   └── __init__.py
└── fixtures/
    └── __init__.py
```

### Step 2: Update pyproject.toml

#### 2.1 Update Python Version Requirement

Change `requires-python` from `">= 3.9"` to `">= 3.12"`.

#### 2.2 Add pytest-cov Dependency

Add `pytest-cov` to test dependencies:

```toml
[tool.poetry.group.test.dependencies]
pytest = "^9.0.0"
pytest-cov = "^7.0.0"
coverage = "^7.6.0"
```

#### 2.3 Add pytest Configuration

```toml
[tool.pytest.ini_options]
minversion = "9.0"
addopts = ["-ra", "-q", "--strict-markers"]
testpaths = ["tests"]
pythonpath = ["."]
markers = [
    "unit: Unit tests",
    "integration: Integration tests",
    "slow: Slow tests",
]
```

#### 2.4 Add Coverage Configuration

```toml
[tool.coverage.run]
source = ["client", "common", "server"]
branch = true
omit = ["tests/*", "*/__pycache__/*"]

[tool.coverage.report]
exclude_lines = [
    "pragma: no cover",
    "if TYPE_CHECKING:",
    "raise NotImplementedError",
]
show_missing = true
```

#### 2.5 Enable Pyright Basic Mode

Change `typeCheckingMode` from `"off"` to `"basic"`:

```toml
[tool.pyright]
venvPath = "."
venv = ".venv"
typeCheckingMode = "basic"
pythonVersion = "3.12"
# Suppress errors for system-installed dependencies
reportMissingImports = "warning"
reportMissingModuleSource = false
```

### Step 3: Update ruff.toml

Change `target-version` from `"py39"` to `"py312"`:

```toml
target-version = "py312"
```

### Step 4: Create Architecture Enforcement Tests

Create tests that verify:

- `server/` does not import from `client/`
- `client/` does not import from `server/`
- Both only import from `common/`

### Step 5: Create D-Bus Mock Infrastructure

Create mock fixtures for D-Bus testing in `tests/conftest.py`.

### Step 6: Write Initial Tests (10+ tests)

1. **Architecture tests** (3 tests):
   - Test server isolation
   - Test client isolation
   - Test common module accessibility

2. **Constants tests** (3 tests):
   - Test version constant exists
   - Test log levels are defined
   - Test file paths are strings

3. **Utility tests** (4+ tests):
   - Test basic utility functions
   - Test configuration parsing
   - Test D-Bus mock works

---

## Files to Create

| File | Purpose |
|------|---------|
| `tests/__init__.py` | Package marker |
| `tests/conftest.py` | Shared fixtures, D-Bus mocks |
| `tests/unit/__init__.py` | Package marker |
| `tests/unit/test_architecture.py` | Architecture enforcement tests |
| `tests/unit/test_constants.py` | Constants module tests |
| `tests/integration/__init__.py` | Package marker |
| `tests/fixtures/__init__.py` | Package marker |
| `tests/fixtures/dbus_mocks.py` | D-Bus mock infrastructure |

## Files to Modify

| File | Changes |
|------|---------|
| `pyproject.toml` | Python 3.12+, pytest config, coverage config, pyright basic mode |
| `ruff.toml` | target-version = "py312" |
| `justfile` | Update test recipe to use pytest-cov properly |

---

## Validation Checklist

After implementation:

- [ ] `poetry install` succeeds
- [ ] `just test` runs and passes
- [ ] `just validate` passes
- [ ] `poetry run pyright` runs with basic mode
- [ ] At least 10 tests exist and pass
- [ ] Coverage report is generated

---

## Commit Message Template

```text
feat(testing): implement Milestone 0 - testing infrastructure

- Create tests/ directory structure with unit/, integration/, fixtures/
- Add pytest configuration in pyproject.toml
- Add pytest-cov for coverage reporting
- Add architecture enforcement tests (server/client isolation)
- Create D-Bus mock infrastructure for testing
- Update Python requirement to 3.12+
- Update ruff target-version to py312
- Enable Pyright type checking in basic mode

Implements: Milestone 0 from docs/modernize-plan.md
```

---

## Risk Assessment

| Risk | Mitigation |
|------|------------|
| Pyright basic mode reveals many errors | Use `reportMissingImports = "warning"` initially |
| Python 3.12 breaks compatibility | Ubuntu 24.04 LTS ships with Python 3.12 |
| D-Bus mocks don't cover all cases | Start with basic mocks, expand as needed |
