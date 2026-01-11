# Milestone 5: GTK4 Migration - Implementation Plan

**Date:** January 9, 2025
**Status:** Planning Complete
**Note:** This is a future milestone. GTK4 migration is a significant undertaking
and should be planned as a separate project phase after all previous milestones are complete.

---

## Overview

This document provides a comprehensive plan for migrating the timekpr-next GUI from
GTK3 to GTK4. This migration involves significant breaking changes and requires
careful planning and execution.

### Prerequisites

Before starting GTK4 migration, ensure:

- [x] Milestone 0: Testing Infrastructure - Complete
- [x] Milestone 1: Type Hints and Data Structures - Complete
- [x] Milestone 2: Logging Modernization - Complete
- [x] Milestone 3: D-Bus Modernization - Complete
- [x] Milestone 4: Code Quality and Naming - Complete
- [ ] Comprehensive GUI test coverage (manual test plan at minimum)

---

## Task M5.1: Audit Current GTK3 Usage

**Status:** ✅ Completed

### Glade Files Inventory

The project uses 3 Glade files for UI definitions:

| File | Purpose | Size |
|------|---------|------|
| `resource/client/forms/about.glade` | About dialog | 64 lines |
| `resource/client/forms/admin.glade` | Admin interface | ~1500 lines |
| `resource/client/forms/client.glade` | Client interface | ~800 lines |

### Widget Usage Summary

Analysis of all Glade files reveals the following widget usage:

| Widget | Count | GTK4 Status |
|--------|-------|-------------|
| GtkLabel | 112 | ✅ Available |
| GtkBox | 77 | ✅ Available (child properties removed) |
| GtkImage | 32 | ✅ Available |
| GtkButton | 31 | ✅ Available (stock icons removed) |
| GtkGrid | 29 | ✅ Available |
| GtkAdjustment | 29 | ✅ Available |
| GtkListStore | 16 | ✅ Available |
| GtkTreeView | 14 | ✅ Available |
| GtkScrolledWindow | 14 | ✅ Available |
| GtkRadioButton | 15 | ⚠️ Use GtkCheckButton with group |
| GtkCheckButton | 15 | ✅ Available |
| GtkSpinButton | 13 | ✅ Available |
| GtkSeparator | 10 | ✅ Available |
| GtkTreeSelection | 14 | ✅ Available |
| GtkNotebook | 3 | ✅ Available |
| GtkStatusbar | 3 | ❌ Removed (use GtkLabel) |
| GtkButtonBox | 2 | ❌ Removed (use GtkBox) |
| GtkAlignment | 3 | ❌ Removed (use widget margins) |
| GtkFixed | 2 | ✅ Available |
| GtkEventBox | 1 | ❌ Removed (use event controllers) |
| GtkEntry | 1 | ✅ Available |
| GtkComboBox | 1 | ✅ Available |
| GtkApplicationWindow | 1 | ✅ Available |
| GtkAboutDialog | 1 | ✅ Available |
| GtkDialog | 1 | ⚠️ Deprecated (use GtkWindow) |

### Deprecated Properties Found

The following GTK3 properties are deprecated or removed in GTK4:

| Property | Count | GTK4 Replacement |
|----------|-------|------------------|
| `expand` (child property) | 178 | `hexpand`/`vexpand` on child widget |
| `fill` (child property) | 178 | `halign`/`valign` set to `GTK_ALIGN_FILL` |
| `position` (child property) | 194 | Use container-specific methods |
| `margin-left` | 68 | `margin-start` |
| `margin-right` | 62 | `margin-end` |
| `stock` (GtkImage) | 30 | Use icon names or GtkPicture |
| `use-stock` (GtkButton) | ~20 | Use `icon-name` property |
| `shadow-type` | 14 | Removed (use CSS) |

### Python GUI Code Analysis

#### Files Using GTK

| File | GTK Usage | Lines |
|------|-----------|-------|
| `client/gui/admingui.py` | Main admin GUI | ~1000+ |
| `client/gui/clientgui.py` | Client tray GUI | ~500+ |
| `client/interface/ui/appindicator.py` | AppIndicator tray | 137 |
| `client/interface/ui/statusicon.py` | StatusIcon tray | 150 |
| `client/interface/ui/notificationarea.py` | Base notification | ~100 |

#### GTK3-Specific Patterns Found

1. **GLib.MainLoop usage** - Replace with GtkApplication
2. **Gtk.Builder.connect_signals()** - Deprecated, use template callbacks
3. **Gtk.StatusIcon** - Removed in GTK4
4. **Gtk.Menu** - Removed, use GtkPopoverMenu
5. **Gtk.UIManager** - Removed, use GtkBuilder or programmatic menus
6. **Gtk.ActionGroup** - Removed, use GAction

### Signal Handlers Requiring Migration

The following event signals need to be replaced with event controllers:

| GTK3 Signal | GTK4 Replacement |
|-------------|------------------|
| `button-press-event` | GtkGestureClick |
| `button-release-event` | GtkGestureClick |
| `key-press-event` | GtkEventControllerKey |
| `key-release-event` | GtkEventControllerKey |
| `scroll-event` | GtkEventControllerScroll |
| `motion-notify-event` | GtkEventControllerMotion |
| `enter-notify-event` | GtkEventControllerMotion |
| `leave-notify-event` | GtkEventControllerMotion |
| `focus-in-event` | GtkEventControllerFocus |
| `focus-out-event` | GtkEventControllerFocus |
| `destroy` | Use `close-request` for windows |

---

## Task M5.2: Plan UI File Migration

**Status:** ✅ Completed

### Migration Options Evaluated

#### Option 1: gtk4-builder-tool (Recommended)

**Pros:**
- Official GTK tool
- Automated conversion of most properties
- Maintains XML format

**Cons:**
- Requires manual fixups after conversion
- Some widgets need complete replacement

**Command:**

```bash
gtk4-builder-tool simplify --3to4 --replace resource/client/forms/admin.glade
```

#### Option 2: Blueprint

**Pros:**
- Modern, concise syntax
- Better IDE support with Language Server
- Designed for GTK4

**Cons:**
- Still experimental (as of 2025)
- Additional build dependency
- Learning curve for contributors

**Note:** Blueprint has a porting tool from XML:

```bash
blueprint-compiler port <path-to-glade-file>
```

#### Option 3: Programmatic UI

**Pros:**
- No external files to maintain
- Full type checking in Python
- Easier debugging

**Cons:**
- More verbose
- Harder to visualize UI structure
- Major rewrite required

### Recommended Approach

1. **Phase 1:** Use `gtk4-builder-tool simplify --3to4` for initial conversion
2. **Phase 2:** Manual fixups for removed widgets and properties
3. **Phase 3:** Consider Blueprint for new UI components (optional)

### UI File Migration Checklist

For each Glade file:

- [ ] Run `gtk4-builder-tool simplify --3to4 --replace <file>`
- [ ] Replace GtkStatusbar with GtkLabel
- [ ] Replace GtkButtonBox with GtkBox
- [ ] Replace GtkAlignment with margin properties
- [ ] Remove GtkEventBox (add event controllers in code)
- [ ] Replace stock icons with icon names
- [ ] Convert child properties to widget properties
- [ ] Replace `margin-left`/`margin-right` with `margin-start`/`margin-end`
- [ ] Update GtkRadioButton to GtkCheckButton with group
- [ ] Test UI rendering with `gtk4-builder-tool preview`

---

## Task M5.3: Create GTK4 Branch

**Status:** ✅ Documented (Do Not Execute)

### Branch Strategy

**Note:** Do not create the branch until all prerequisites are complete.

```bash
# When ready to start GTK4 migration:
git checkout -b modernize/milestone-5-gtk4

# Create sub-branches for each major component:
git checkout -b modernize/m5.1-ui-file-migration
git checkout -b modernize/m5.2-widget-updates
git checkout -b modernize/m5.3-event-controllers
git checkout -b modernize/m5.4-appindicator-replacement
```

### Parallel Maintenance Strategy

During the transition period:

1. Maintain GTK3 version on `main` branch
2. Develop GTK4 version on `modernize/milestone-5-gtk4`
3. Cherry-pick bug fixes between branches
4. Set a cutoff date for GTK3 support

---

## Task M5.4: Migrate Widgets

**Status:** ✅ Documented

### Widget Migration Guide

#### GtkStatusbar → GtkLabel

```python
# GTK3
statusbar = builder.get_object("timekprStatusBar")
statusbar.push(context_id, "Status message")

# GTK4
status_label = builder.get_object("timekprStatusLabel")
status_label.set_text("Status message")
```

#### GtkButtonBox → GtkBox

```xml
<!-- GTK3 -->
<object class="GtkButtonBox">
  <property name="layout-style">end</property>
</object>

<!-- GTK4 -->
<object class="GtkBox">
  <property name="halign">end</property>
  <property name="spacing">6</property>
</object>
```

#### Stock Icons → Icon Names

```xml
<!-- GTK3 -->
<property name="stock">gtk-apply</property>

<!-- GTK4 -->
<property name="icon-name">emblem-ok-symbolic</property>
```

Common icon replacements:

| Stock Icon | Icon Name |
|------------|-----------|
| `gtk-apply` | `emblem-ok-symbolic` |
| `gtk-cancel` | `window-close-symbolic` |
| `gtk-add` | `list-add-symbolic` |
| `gtk-remove` | `list-remove-symbolic` |
| `gtk-delete` | `edit-delete-symbolic` |
| `gtk-new` | `document-new-symbolic` |
| `gtk-info` | `dialog-information-symbolic` |
| `gtk-properties` | `emblem-system-symbolic` |
| `gtk-about` | `help-about-symbolic` |

#### GtkRadioButton → GtkCheckButton with Group

```python
# GTK3
radio1 = Gtk.RadioButton.new_with_label(None, "Option 1")
radio2 = Gtk.RadioButton.new_with_label_from_widget(radio1, "Option 2")

# GTK4
radio1 = Gtk.CheckButton.new_with_label("Option 1")
radio2 = Gtk.CheckButton.new_with_label("Option 2")
radio2.set_group(radio1)
```

#### Event Signals → Event Controllers

```python
# GTK3
widget.connect("button-press-event", self.on_button_press)

def on_button_press(self, widget, event):
    if event.button == 3:  # Right click
        self.show_context_menu()

# GTK4
gesture = Gtk.GestureClick.new()
gesture.set_button(3)  # Right click
gesture.connect("pressed", self.on_right_click)
widget.add_controller(gesture)

def on_right_click(self, gesture, n_press, x, y):
    self.show_context_menu()
```

#### GtkMenu → GtkPopoverMenu

```python
# GTK3
menu = Gtk.Menu()
item = Gtk.MenuItem(label="Action")
menu.append(item)
menu.show_all()
menu.popup(None, None, None, None, 0, Gtk.get_current_event_time())

# GTK4
menu_model = Gio.Menu()
menu_model.append("Action", "app.action")
popover = Gtk.PopoverMenu.new_from_model(menu_model)
popover.set_parent(widget)
popover.popup()
```

#### GLib.MainLoop → GtkApplication

```python
# GTK3
class timekprAdminGUI:
    def __init__(self):
        self._mainLoop = GLib.MainLoop()

    def startAdminGUI(self):
        self._timekprAdminForm.show()
        self._mainLoop.run()

    def finishTimekpr(self):
        self._mainLoop.quit()

# GTK4
class TimekprAdminApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.timekpr.admin")

    def do_activate(self):
        window = self.build_window()
        window.present()

    def build_window(self):
        builder = Gtk.Builder()
        builder.add_from_file("admin.ui")
        return builder.get_object("TimekprApplicationWindow")

# Entry point
app = TimekprAdminApp()
app.run(sys.argv)
```

---

## Task M5.5: Update AppIndicator Handling

**Status:** ✅ Documented

### Current Implementation Analysis

The project currently supports multiple tray icon backends:

1. **AyatanaAppIndicator3** (preferred)
2. **AppIndicator3** (fallback)
3. **GtkStatusIcon** (legacy fallback)

### GTK4 Tray Icon Options

#### Option 1: libayatana-appindicator-glib (Recommended for Desktop Environments)

**Note:** `libayatana-appindicator` is deprecated. Use `libayatana-appindicator-glib` instead.

```python
# Updated import for GTK4 compatibility
import gi
gi.require_version("Gtk", "4.0")
gi.require_version("AyatanaAppIndicator3", "0.1")  # Still uses GTK3 internally
from gi.repository import Gtk, AyatanaAppIndicator3 as AppIndicator
```

**Important:** As of 2025, AyatanaAppIndicator3 still uses GTK3 internally.
This may require running the indicator in a separate process or waiting for
a GTK4-compatible version.

#### Option 2: XDG Desktop Portal + Notifications (GNOME Recommended)

For GNOME 40+, there is no system tray. The recommended approach is:

1. Use **Background Portal** to run in background
2. Use **Notifications** for user interaction
3. Use **GtkApplication** for single-instance management

```python
from gi.repository import Gio, Gtk

class TimekprClientApp(Gtk.Application):
    def __init__(self):
        super().__init__(
            application_id="org.timekpr.client",
            flags=Gio.ApplicationFlags.FLAGS_NONE
        )
        self.hold()  # Keep running in background

    def send_notification(self, title, body, priority="normal"):
        notification = Gio.Notification.new(title)
        notification.set_body(body)
        notification.set_priority(
            Gio.NotificationPriority.HIGH if priority == "critical"
            else Gio.NotificationPriority.NORMAL
        )
        self.send_notification("time-warning", notification)
```

#### Option 3: StatusNotifierItem (KDE/Plasma)

For KDE Plasma and other desktops supporting StatusNotifierItem:

```python
# Use libdbusmenu and StatusNotifierItem D-Bus interface
# This requires implementing the org.kde.StatusNotifierItem interface
```

### Recommended Strategy

1. **Primary:** Use GtkApplication with Notifications (works everywhere)
2. **Optional:** Support AyatanaAppIndicator for desktops that support it
3. **Fallback:** Background Portal for GNOME

### Implementation Plan

```python
# client/interface/ui/tray_gtk4.py

import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gio, GLib

class TimekprTrayManager:
    """GTK4-compatible tray/notification manager."""

    def __init__(self, app: Gtk.Application):
        self._app = app
        self._indicator = None
        self._try_init_indicator()

    def _try_init_indicator(self):
        """Try to initialize system tray indicator if available."""
        try:
            # Try AyatanaAppIndicator (may not work with GTK4)
            gi.require_version("AyatanaAppIndicator3", "0.1")
            from gi.repository import AyatanaAppIndicator3 as AppIndicator
            # Note: This may require a separate GTK3 process
            self._indicator = AppIndicator.Indicator.new(
                "timekpr-client",
                "timekpr",
                AppIndicator.IndicatorCategory.APPLICATION_STATUS
            )
            self._indicator.set_status(AppIndicator.IndicatorStatus.ACTIVE)
        except (ImportError, ValueError):
            # Fall back to notifications only
            self._indicator = None

    def set_time_left(self, time_str: str, priority: str):
        """Update time left display."""
        if self._indicator:
            self._indicator.set_label(time_str, "")

        # Always send notification for important updates
        if priority in ("warning", "critical"):
            self._send_notification(
                "Time Warning",
                f"Time remaining: {time_str}",
                priority
            )

    def _send_notification(self, title: str, body: str, priority: str):
        """Send desktop notification."""
        notification = Gio.Notification.new(title)
        notification.set_body(body)
        if priority == "critical":
            notification.set_priority(Gio.NotificationPriority.URGENT)
        self._app.send_notification("timekpr-warning", notification)
```

---

## Dependencies

### New Dependencies for GTK4

```toml
# pyproject.toml additions
[tool.poetry.dependencies]
PyGObject = ">=3.42.0"  # GTK4 support requires 3.42+

[tool.poetry.group.dev.dependencies]
# For UI file validation
# gtk4-builder-tool is part of gtk4 package, not a Python dependency
```

### System Dependencies

```bash
# Ubuntu 24.04+
sudo apt install libgtk-4-dev gir1.2-gtk-4.0

# For AppIndicator (optional)
sudo apt install gir1.2-ayatanaappindicator3-0.1

# For Blueprint (optional)
sudo apt install blueprint-compiler
```

---

## Testing Strategy

### Manual Test Plan

Before and after migration, verify:

1. **Admin GUI:**
   - [ ] Window opens correctly
   - [ ] All tabs are accessible
   - [ ] User selection works
   - [ ] Time limit configuration works
   - [ ] Settings save correctly

2. **Client GUI:**
   - [ ] Tray icon appears (where supported)
   - [ ] Time left display updates
   - [ ] Configuration dialog opens
   - [ ] Notifications appear
   - [ ] About dialog works

3. **Cross-Desktop Testing:**
   - [ ] GNOME (no tray, notifications only)
   - [ ] KDE Plasma (system tray)
   - [ ] XFCE (system tray)
   - [ ] MATE (system tray)

### Automated Tests

```python
# tests/integration/test_gtk4_gui.py

import pytest
from unittest.mock import MagicMock, patch

@pytest.fixture
def mock_gtk4():
    """Mock GTK4 for headless testing."""
    with patch.dict('sys.modules', {
        'gi': MagicMock(),
        'gi.repository': MagicMock(),
    }):
        yield

def test_admin_window_creation(mock_gtk4):
    """Test admin window can be created."""
    # Test implementation
    pass

def test_notification_sending(mock_gtk4):
    """Test notifications are sent correctly."""
    # Test implementation
    pass
```

---

## Risk Mitigation

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| AppIndicator incompatible with GTK4 | High | Medium | Use notifications as primary, indicator as optional |
| UI file conversion incomplete | Medium | High | Manual review of all converted files |
| Event handler migration breaks functionality | Medium | High | Comprehensive testing, gradual migration |
| GTK4 not available on target systems | Low | High | Document minimum system requirements |

---

## Timeline Estimate

| Phase | Duration | Description |
|-------|----------|-------------|
| Preparation | 1 week | Set up GTK4 development environment |
| UI File Migration | 2 weeks | Convert and fix all Glade files |
| Code Migration | 3 weeks | Update Python code for GTK4 |
| AppIndicator | 1 week | Implement new tray/notification system |
| Testing | 2 weeks | Cross-desktop testing and bug fixes |
| **Total** | **9 weeks** | |

---

## Web Sources Used

1. **GTK4 Migration Guide:** https://docs.gtk.org/gtk4/migrating-3to4.html
   - Official migration documentation from GTK project
   - Comprehensive list of API changes

2. **Blueprint Documentation:** https://gnome.pages.gitlab.gnome.org/blueprint-compiler/
   - Modern UI definition language for GTK4
   - Includes porting tool from XML

3. **gtk4-builder-tool Documentation:** https://docs.gtk.org/gtk4/gtk4-builder-tool.html
   - Official tool for UI file manipulation
   - `--3to4` option for migration

4. **GNOME Discourse - System Tray Icons in GTK4:** https://discourse.gnome.org/t/system-tray-icons-in-gtk4/22615
   - Community discussion on tray icon alternatives
   - Recommendation to use Background Portal + Notifications

5. **libayatana-appindicator-glib:** Ubuntu Mailing Lists (2025)
   - libayatana-appindicator is deprecated
   - libayatana-appindicator-glib is the replacement

---

## Conclusion

GTK4 migration is a significant undertaking that requires careful planning.
The key challenges are:

1. **Widget API changes** - Many properties and child properties removed
2. **Event handling** - Complete rewrite using event controllers
3. **Tray icons** - No native GTK4 solution, requires platform-specific handling
4. **Testing** - Requires testing across multiple desktop environments

The recommended approach is to:

1. Complete all prerequisite milestones first
2. Use `gtk4-builder-tool --3to4` for initial UI file conversion
3. Migrate to GtkApplication pattern
4. Implement notification-based user feedback as primary
5. Support AppIndicator as optional enhancement
6. Maintain GTK3 version during transition period
