# Architecture

**Baseline:** Quipmigo V2.0.0. Quipmigo is a local-first, single-user
Windows desktop application written in Python/PySide6, with an embedded local
HTML 3D renderer and SQLite storage.

## System context

```mermaid
flowchart LR
    Win[Windows session / idle / hotkey] --> Host[Qt desktop host]
    User[User] --> UI[Dashboard / tray / task dialogs]
    UI <--> Host
    Host <--> Scheduler[Reminder scheduler]
    Host <--> Store[Task and hydration services]
    Scheduler --> Store
    Store <--> DB[(SQLite)]
    Host <--> Comedy[Persistent dialogue selector]
    Host --> Native[Interactive reminder popup]
    Host <--> Renderer[Qt WebEngine: local HTML]
    Comedy --> Renderer
    Renderer --> Overlay[Transparent character layer]
    Host --> Config[Local settings and logs]
```

## Module boundaries

| Module | Responsibility |
|---|---|
| `main.py` | Args, diagnostics, integrity gate, local logging, single-instance lock and startup |
| `desktop/host.py` | Dashboard, performance lifecycle, coordination of reminders and native UI |
| `desktop/core.py` | Version, validated settings, trigger constants, popup geometry |
| `desktop/tasks_ui.py` | Task page, quick entry, planning and review dialogs |
| `desktop/polish.py`, `reminder_art.py` | Native controls, themes, reminder illustrations and hydration gauge |
| `desktop/session.py`, `native_events.py`, `hotkey.py`, `windows.py` | Window-bound native notifications, shortcuts, idle and lock requests |
| `desktop/tray_hover.py`, `reminder_status.py` | Tray hover and real reminder state presentation |
| `desktop/comedy.py` | Eligible dialogue choice and persisted no-repeat rotation |
| `desktop/recovery.py`, `release.py` | Snapshot validation, fallback, integrity and backup |
| `tasks/store.py` | SQLite migrations, project/task CRUD, planning and due queries |
| `tasks/reminders.py` | Active-time timers, morning/evening eligibility and durable reviews |
| `tasks/deadlines.py`, `hydration.py` | Deadline summaries and idempotent consumption records |
| `assets/desktop_overlay.html` | Bundled self-contained renderer with 3D model, motion, web effects and dialogue |
| `src/`, `godot/`, `playground/` | Character behavior modules, prototype resources and offline labs |

## Performance state flow

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Loading: Eligible reminder / preview
    Loading --> Entrance: Renderer ready
    Loading --> NativeFallback: Watchdog / error
    Entrance --> Dialogue
    Entrance --> NativeFallback: Timeout / invalid state
    Dialogue --> Reaction: Response or allowed timeout
    NativeFallback --> Reaction: Response or allowed timeout
    Reaction --> Idle: Exit / cleanup
    Dialogue --> Idle: Stop / interruption
```

The host passes the selected dialogue ID to both rendering and fallback
paths. Native cards receive input independently of the transparent character
layer. A stop or watchdog tears down stalled rendering. Idle rendering is
released after inactivity; CPU/GPU behavior still depends on the target.

## Persistence

| Storage | Data |
|---|---|
| `tasks.sqlite3` schema 3 | Tasks, projects, daily plan items, deadline notices, water log, daily reviews, skips, last-shown and deferred-review records |
| `settings.json` | Themes, triggers, interval controls, shortcut and language/humour |
| `comedy-history.json` | Recently used dialogue IDs |
| `quipmigo.log` | Rotating technical diagnostics |
| renderer integrity manifest | Exact expected renderer size and SHA-256 |

Initialization adds migrations and review tables without resetting existing
tasks. Water receipts have a unique identifier to prevent duplicated
scheduled acknowledgments. Database access uses parameterized queries, foreign
keys and local calendar date keys. Settings are validated and atomically
replaced. Review snapshots and deferrals are durable; the host never replaces
an OS logout with a prolonged modal block.

## Installation and versioning

The self-contained PyInstaller application is installed per user into
%LOCALAPPDATA%\Programs\Quipmigo; user data remains in
%LOCALAPPDATA%\Quipmigo. The Inno Setup definition uses a fixed AppId and
reuses the installation directory. A named running-app mutex prevents setup
or uninstall while the app is running. The first-launch legacy migration
uses a SQLite backup, staged publication and the old instance lock. It never
overwrites an existing Quipmigo data folder.

## Trust boundaries and limits

Only the bundled renderer is allowed by the local resource policy; a
hash-based CSP is part of the renderer. The manifest checks exact contents but
is not a code-signing mechanism. No embedded cloud service/API token is
required. Windows session events are best-effort and require the application
to be running. Idle measurement is not physical motion detection. Refer to
[Security and privacy](../SECURITY.md).

Historical motion and design specifications are in [Archive](archive/README.md);
they are not additional implemented features.
