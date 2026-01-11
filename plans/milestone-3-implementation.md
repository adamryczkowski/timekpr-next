# Milestone 3: D-Bus Modernization - Implementation Plan

**Date:** January 9, 2025
**Status:** In Progress

## Overview

This milestone migrates the D-Bus implementation from `dbus-python` to `dbus-fast` for modern async D-Bus support.

## Key Changes

### M3.1 Add dbus-fast as dependency

- Document `python3-dbus-fast` as a system dependency in README.md
- Available in Debian as `python3-dbus-fast`
- Available via pip as `dbus-fast`

### M3.2 Create D-Bus interface abstraction layer

Create `common/dbus/` directory with:

- `__init__.py` - Package initialization
- `interfaces.py` - Abstract interface definitions
- `types.py` - D-Bus type definitions and TypedDicts
- `constants.py` - D-Bus-specific constants (moved from main constants)

### M3.3 Implement server D-Bus interface with dbus-fast

Create `server/interface/dbus_fast/` directory with:

- `__init__.py` - Package initialization
- `daemon.py` - Main daemon service using dbus-fast ServiceInterface
- `user_service.py` - User-specific D-Bus service

### M3.4 Implement client D-Bus connector with dbus-fast

Create `client/interface/dbus_fast/` directory with:

- `__init__.py` - Package initialization
- `administration.py` - Admin client using dbus-fast ProxyInterface
- `daemon.py` - User client for daemon communication

### M3.5 Create migration path

- Add `TIMEKPR_USE_DBUS_FAST` environment variable feature flag
- Create factory functions to select implementation based on flag
- Default to old implementation for backward compatibility

### M3.6 Add tests for D-Bus interfaces

- Unit tests for interface abstraction layer
- Integration tests for dbus-fast implementation (mocked)

## D-Bus Interface Summary

From `common/constants/constants.py`:

| Interface | Name |
|-----------|------|
| Bus Name | `com.timekpr.server` |
| Server Path | `/com/timekpr/server` |
| Admin Interface | `com.timekpr.server.admin` |
| User Limits Interface | `com.timekpr.server.user.limits` |
| User Admin Interface | `com.timekpr.server.user.admin` |
| User Session Attribute Interface | `com.timekpr.server.user.sessionattributes` |
| User Notification Interface | `com.timekpr.server.user.notifications` |
| User Notification Path Prefix | `/com/timekpr/server/user/` |

## Implementation Notes

### dbus-fast Key Concepts

1. **ServiceInterface** - Base class for D-Bus services
   - Use `@dbus_method()` decorator for methods
   - Use `@dbus_property()` decorator for properties
   - Use `@dbus_signal()` decorator for signals

2. **MessageBus** - Connection to D-Bus
   - `dbus_fast.aio.MessageBus` for asyncio
   - `dbus_fast.glib.MessageBus` for GLib main loop (used by GTK)

3. **ProxyObject/ProxyInterface** - Client-side proxies
   - `bus.get_proxy_object()` to get proxy
   - `proxy.get_interface()` to get interface

### GLib Integration

Since timekpr-next uses GTK and GLib main loop, we need to use:

- `dbus_fast.glib.MessageBus` for the message bus
- `dbus_fast.glib.ProxyObject` for client proxies

## Files to Create

```
common/dbus/
├── __init__.py
├── interfaces.py
├── types.py
└── factory.py

server/interface/dbus_fast/
├── __init__.py
├── daemon.py
└── user_service.py

client/interface/dbus_fast/
├── __init__.py
├── administration.py
└── daemon.py

tests/unit/
└── test_dbus_interfaces.py
```

## Web Sources Used

1. **dbus-fast Documentation:** https://dbus-fast.readthedocs.io/en/latest/
2. **dbus-fast PyPI:** https://pypi.org/project/dbus-fast/
3. **dbus-fast High Level Service:** https://dbus-fast.readthedocs.io/en/latest/high-level-service/index.html
4. **dbus-fast High Level Client:** https://dbus-fast.readthedocs.io/en/latest/high-level-client/index.html
5. **dbus-fast Message Bus:** https://dbus-fast.readthedocs.io/en/latest/message-bus/index.html
