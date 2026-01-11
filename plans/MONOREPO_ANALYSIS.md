# Monorepo Architecture Analysis for timekpr-next

**Date:** January 9, 2025
**Question:** Should timekpr-next be restructured as a monorepo with three independent Python packages?

---

## Current Architecture

The project currently has three logical components that share a common namespace (`timekpr`):

```
timekpr/
├── client/          # User-facing client (tray icon, notifications)
├── server/          # System daemon (timekprd)
└── common/          # Shared utilities, constants, logging
```

### Current Dependency Graph

Based on import analysis, the dependency structure is:

```mermaid
graph TD
    subgraph Current Structure
        SERVER[server/] --> COMMON[common/]
        CLIENT[client/] --> COMMON
        SERVER -.->|D-Bus IPC| CLIENT
    end

    style COMMON fill:#e1f5fe
    style SERVER fill:#fff3e0
    style CLIENT fill:#e8f5e9
```

**Key observations from import analysis:**
- `server/` imports from `common/` (constants, log, utils, config)
- `client/` imports from `common/` (constants, log, utils, config)
- `server/` does NOT import from `client/`
- `client/` does NOT import from `server/`
- Communication between server and client is via **D-Bus IPC**, not direct imports

---

## Proposed Monorepo Structure

If restructured as a monorepo with three independent packages:

```
timekpr-next/
├── packages/
│   ├── timekpr-common/
│   │   ├── pyproject.toml
│   │   └── src/timekpr/common/
│   ├── timekpr-server/
│   │   ├── pyproject.toml      # depends on timekpr-common
│   │   └── src/timekpr/server/
│   └── timekpr-client/
│       ├── pyproject.toml      # depends on timekpr-common
│       └── src/timekpr/client/
├── pyproject.toml              # workspace root
└── justfile                    # unified build commands
```

---

## Pros and Cons Analysis

### Pros of Monorepo with Separate Packages

| Benefit | Relevance to timekpr-next |
|---------|---------------------------|
| **Explicit dependencies** | ✅ Forces clear boundaries between server, client, and common |
| **Independent versioning** | ⚠️ Marginal - all components are released together as Debian package |
| **Isolated testing** | ✅ Can test each component in isolation |
| **Clearer API contracts** | ✅ Forces `common` to have a well-defined public API |
| **Easier code reuse** | ⚠️ Already sharing via `common/` module |
| **Simplified dependency management** | ⚠️ Already simple - single pyproject.toml |
| **Improved code quality** | ✅ Separation encourages better design |
| **Atomic changes across packages** | ✅ Single commit can update all packages |

### Cons of Monorepo with Separate Packages

| Drawback | Relevance to timekpr-next |
|----------|---------------------------|
| **Increased complexity** | ❌ Significant - Poetry monorepo requires plugins, workarounds |
| **Tooling overhead** | ❌ Need poetry-mono-repo-deps plugin or custom scripts |
| **Build time** | ⚠️ Minor - project is small |
| **Debian packaging complexity** | ❌ Major - current packaging assumes single source tree |
| **Learning curve** | ❌ Contributors need to understand monorepo structure |
| **Merge conflicts** | ⚠️ Minor - small team/solo developer |
| **Version synchronization** | ❌ Must keep all package versions in sync |
| **Development friction** | ❌ Need to install packages in editable mode |

---

## Specific Considerations for timekpr-next

### 1. Debian Packaging Constraint

The project is packaged as a **Debian package** (`package-mode = false` in pyproject.toml). This means:
- It's NOT distributed via PyPI
- Installation is via `apt install timekpr-next`
- The Debian packaging scripts expect a specific directory structure

**Impact:** A monorepo with separate packages would require significant changes to the Debian packaging, which is a major undertaking.

### 2. Team Size

This appears to be a **solo or small team project**. Monorepos provide the most benefit for:
- Large teams needing clear ownership boundaries
- Organizations with multiple teams working on related projects

**Impact:** The overhead of monorepo management may not be justified for a small team.

### 3. Component Coupling

The three components are **tightly coupled by design**:
- They share the same version number
- They're always released together
- They communicate via D-Bus with a shared protocol

**Impact:** Independent versioning (a key monorepo benefit) provides no value here.

### 4. Existing Clean Separation

The current structure already has **clean separation**:
- `server/` doesn't import from `client/`
- `client/` doesn't import from `server/`
- Both depend only on `common/`

**Impact:** The dependency enforcement benefit is already achieved informally.

### 5. Poetry Monorepo Limitations

Poetry doesn't natively support monorepos (issues #2270 and #936). Workarounds include:
- `poetry-mono-repo-deps` plugin (added 2024)
- Custom scripts for path dependencies
- Manual version synchronization

**Impact:** Additional tooling complexity with limited benefit.

---

## Alternative: Namespace Packages Without Monorepo

A middle-ground approach that provides some benefits without full monorepo complexity:

```python
# Keep current structure but enforce boundaries with:
# 1. __all__ exports in common/
# 2. Import linting rules (ruff/pylint)
# 3. Architecture tests (pytest-archunit or similar)
```

This approach:
- ✅ Enforces explicit dependencies via linting
- ✅ No changes to Debian packaging
- ✅ No additional tooling
- ✅ Maintains current simplicity

---

## Recommendation

### **Do NOT restructure as a monorepo with separate packages**

**Rationale:**

1. **Weak benefit argument:** As you noted, with only 3 components, the "forced explicit dependency" benefit is weak. The current structure already achieves clean separation.

2. **Debian packaging complexity:** The project is distributed as a Debian package, not via PyPI. Restructuring would require significant changes to the packaging infrastructure.

3. **Solo/small team:** The overhead of monorepo management (plugins, version sync, editable installs) is not justified for a small team.

4. **Already clean architecture:** The dependency graph is already clean - server and client don't cross-import, both depend on common.

5. **Poetry limitations:** Poetry's monorepo support requires plugins and workarounds, adding complexity.

### Recommended Alternative

Instead of a full monorepo restructure, consider these lighter-weight improvements:

1. **Add architecture tests** to enforce import boundaries:

   ```python
   # tests/test_architecture.py
   def test_server_does_not_import_client():
       # Verify server/ never imports from client/
       ...
   ```

2. **Define explicit public APIs** in `common/__init__.py`:

   ```python
   __all__ = ["constants", "log", "config", ...]
   ```

3. **Add import linting rules** in ruff.toml:

   ```toml
   [lint.per-file-ignores]
   "server/**" = ["TID252"]  # Disallow relative imports from client
   ```

4. **Document component boundaries** in README or ARCHITECTURE.md

These approaches provide the "explicit dependency" benefit without the monorepo overhead.

---

## Summary Table

| Factor | Monorepo | Current + Linting |
|--------|----------|-------------------|
| Explicit dependencies | ✅ Enforced by packaging | ✅ Enforced by linting |
| Debian packaging | ❌ Major changes needed | ✅ No changes |
| Tooling complexity | ❌ Plugins, workarounds | ✅ Minimal |
| Development experience | ⚠️ Editable installs | ✅ Simple |
| Team scalability | ✅ Good for large teams | ⚠️ Adequate for small teams |
| **Recommendation** | ❌ Not recommended | ✅ Recommended |

---

## Web Sources Used

1. **Python Poetry mono repo without limitations** (Medium, Jan 2023, updated 2024)
   - https://gerben-oostra.medium.com/python-poetry-mono-repo-without-limitations-dd63b47dc6
   - Key insight: Poetry requires plugins like `poetry-mono-repo-deps` for monorepo support

2. **When to Use a MonoRepo: Benefits, Drawbacks, and Best Practices** (Medium, Sep 2024)
   - https://medium.com/debugging-diaries/when-to-use-a-monorepo-benefits-drawbacks-and-best-practices
   - Key insight: Monorepos are best for interdependent microservices with focus on code quality; avoid for independent services

3. **DuckDuckGo Search Assist summaries** on Python monorepo best practices
   - Key insight: Monorepos can introduce complexity and are best for large teams

---

## Conclusion

The timekpr-next project should **maintain its current single-package structure** with the existing clean separation between `server/`, `client/`, and `common/`. The benefits of a full monorepo restructure do not outweigh the costs, especially given:

- The Debian packaging constraint
- The small team size
- The already-clean dependency structure
- Poetry's limited native monorepo support

Instead, enforce boundaries through **linting rules and architecture tests**, which provide the "explicit dependency" benefit without the restructuring overhead.
