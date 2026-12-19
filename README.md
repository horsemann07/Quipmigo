<p align="center">
  <img src="docs/images/dexmate-logo.png" width="360" alt="DexMate">
</p>

<h1 align="center">DexMate — Your Desktop Companion</h1>
<p align="center">A hobby project that makes everyday work a little more entertaining.</p>
<p align="center"><code>v1.0.9</code> · Windows 10/11 · Python 3.12 · PySide6 · SQLite · Offline</p>

DexMate lives in the Windows system tray. An animated 3D companion appears with
jokes, water and movement reminders, daily planning, deadline alerts and
end-of-day reviews. The first character is an experimental, procedurally
generated Spider-Man representation.

## Preview

| Overview | Tasks |
|---|---|
| <img src="docs/images/current/overview.png" alt="Overview and countdowns" width="460"> | <img src="docs/images/current/tasks-dark.png" alt="Compact task list with highlighted selection" width="460"> |
| **Cream light theme** | **Daily schedule** |
| <img src="docs/images/current/tasks-cream.png" alt="Warm cream task workspace" width="460"> | <img src="docs/images/current/schedule.png" alt="Morning and evening trigger settings" width="460"> |

| Web swing prototype | Wall crawl prototype |
|---|---|
| <img src="docs/images/web-swing-demo.gif" alt="Web swing demonstration" width="460"> | <img src="docs/images/wall-crawl-demo.gif" alt="Edge crawl demonstration" width="460"> |

UI screenshots were captured using native Qt with synthetic tasks in an
offscreen environment. GIFs are earlier animation prototype demonstrations,
not captures of the current Windows desktop.

## Features

| Area | Capability |
|---|---|
| Character | 13 signature entrances, selected reactions and exits; transparent overlay |
| Comedy | 540 active entries, English/Hinglish, playful/savage filters, persistent rotation |
| Tasks | All tasks / By project, dates, priorities, completion, archive and search |
| Planning | Top 3 or 5 priorities, upcoming deadlines and morning summary |
| Break reminders | Water tracking and walking/stretching active-use timers |
| Evening review | Configurable schedule, review, snooze, deferral and Review & lock |
| Appearance | Dark and warm cream light themes, compact dashboard and tray status |
| Integration | Configurable shortcut, optional Windows sign-in launch, offline storage |

## Quick start

Install Python 3.12 x64 with the Windows Python launcher. Open PowerShell in the
repository root, exit any running DexMate instance, then run:

```powershell
.\scripts\setup.cmd
.\scripts\test.cmd
.\scripts\run.cmd --show
```

Use **Ctrl+Alt+T** for Quick add by default (configurable). Double-click the
tray icon for the dashboard; right-click for actions.

Build the local Windows executable:

```powershell
.\scripts\build.cmd
.\output\portable\DexMate\DexMate.exe --show
```

Keep the portable directory together. The source archive does not include a signed installer.

## Documentation

| Document | Purpose |
|---|---|
| [User guide](docs/USER-GUIDE.md) | Tasks, reminders, schedules, hydration, settings and backup |
| [Architecture](docs/ARCHITECTURE.md) | Modules, data flow, renderer and persistence |
| [Developer guide](docs/DEVELOPMENT.md) | Setup, dependency roles, scripts, builds and Git workflow |
| [Testing and release verification](docs/TESTING.md) | Automated checks, current results, Windows acceptance |
| [Troubleshooting](docs/TROUBLESHOOTING.md) | Runtime startup, rendering, shortcut, scheduling and build problems |
| [Roadmap](docs/ROADMAP.md) | Planned V2.0 and future character work |
| [Security and privacy](SECURITY.md) | Runtime controls, data handling and limitations |
| [Changelog](CHANGELOG.md) | Changes by release |
| [Documentation index](docs/README.md) | Current documents and historical archive |

## Current status

V1.0.9 consolidated source includes all changes from V1.0.6 onward, the native
startup hotfix, final task UI/cream theme polish, and updated daily triggers.
**166/166 source regression tests passed** in the Linux/Qt verification
environment. Native Windows session events, DPI, EXE acceptance and current
dependency vulnerability auditing remain open.

No account, cloud API or network connection is intended for normal runtime.
Task data is stored locally and is not encrypted by DexMate.

## Character and distribution notice

This is an independent hobby project, not an official Marvel product.
Third-party character distribution rights have not been established. The
generated model is not a licensed Marvel asset. Review rights, licensing,
security and native Windows acceptance before publishing or distributing
character assets, previews or binaries. An existing code license does not
grant rights to third-party characters.
