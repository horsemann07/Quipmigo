<p align="center">
  <img src="docs/images/dexmate-logo.png" width="360" alt="DexMate">
</p>

<h1 align="center">DexMate — Your Desktop Companion</h1>
<p align="center">A hobby project that makes everyday work a little more entertaining.</p>
<p align="center">
  <a href="https://github.com/horsemann07/dexmate/actions"><img src="https://img.shields.io/github/check-suites/horsemann07/dexmate/master?label=CI%2FCD%20%28master%29&logo=githubactions&logoColor=white" alt="CI/CD checks on master"></a>
  <a href="https://github.com/horsemann07/dexmate/actions?query=branch%3Av2.0.0"><img src="https://img.shields.io/github/check-suites/horsemann07/dexmate/v2.0.0?label=Release%20checks%20%28v2.0.0%29&logo=githubactions&logoColor=white" alt="V2.0.0 release check suites"></a>
  <a href="https://github.com/horsemann07/dexmate/releases/latest"><img src="https://img.shields.io/github/v/release/horsemann07/dexmate?label=Latest%20release&sort=semver&logo=github" alt="Latest published GitHub release"></a>
  <a href="https://github.com/horsemann07/dexmate/tags"><img src="https://img.shields.io/github/v/tag/horsemann07/dexmate?label=Latest%20tag&sort=semver&logo=git" alt="Latest Git tag"></a>
  <a href="https://github.com/horsemann07/dexmate/blob/master/LICENSE"><img src="https://img.shields.io/github/license/horsemann07/dexmate?label=Code%20license" alt="Repository code license"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v2.0.0-BD2B4A" alt="V2.0.0">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4" alt="Windows 10 and 11 target">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12">
  <img src="https://img.shields.io/badge/PySide6-6.8.3-41CD52?logo=qt&logoColor=white" alt="PySide6 6.8.3">
  <img src="https://img.shields.io/badge/SQLite-Local%20storage-003B57?logo=sqlite&logoColor=white" alt="Local SQLite storage">
  <img src="https://img.shields.io/badge/Runtime-Offline-64748B" alt="Offline runtime">
</p>

<p align="center">
  <a href="#preview">Preview</a> · <a href="#features">Features</a> ·
  <a href="#quick-start">Quick start</a> · <a href="#release-and-ci-cd">Release &amp; CI/CD</a> ·
  <a href="#documentation">Documentation</a> · <a href="https://github.com/horsemann07/dexmate/releases">Releases</a>
</p>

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

## What's included in V2.0.0

- Compact Overview and Tasks workspace with project management, advanced filters,
  priority/status indicators and visible selection.
- Configurable morning and evening triggers, durable review deferrals,
  Review & lock, and an evening review that never auto-dismisses.
- Illustrated reminders, persistent water tracking, walking/stretching timers
  and deadline notifications.
- Persistent English/Hinglish comedy rotation with 13 character entrances.
- Dark and cream light themes, updated tray behavior and Windows startup hotfix.
- Consolidated user, developer, architecture, testing and troubleshooting
  documentation with versioned historical records.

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
| [Roadmap](docs/ROADMAP.md) | Future character work and release planning |
| [Security and privacy](SECURITY.md) | Runtime controls, data handling and limitations |
| [Changelog](CHANGELOG.md) | Changes by release |
| [Documentation index](docs/README.md) | Current documents and historical archive |

## Release and CI-CD

| Release information | Location |
|---|---|
| Selected release version | **v2.0.0** |
| Latest published GitHub release | [Releases](https://github.com/horsemann07/dexmate/releases/latest) |
| Version tags | [Tags](https://github.com/horsemann07/dexmate/tags) |
| CI/CD checks and build logs | [GitHub Actions](https://github.com/horsemann07/dexmate/actions) |
| V2.0.0 tag details | [v2.0.0 release](https://github.com/horsemann07/dexmate/releases/tag/v2.0.0) |
| Technical release history | [Changelog](CHANGELOG.md) |

The dynamic badges at the top report master-branch and v2.0.0 check-suite
results, latest published release and latest version tag. They update from
GitHub rather than displaying a hardcoded passing state. Tag checks and release
details become available when that tag and its workflow runs are published.

### Verification

| Check | Recorded status |
|---|---|
| Consolidated source regression tests | 166/166 passed (Linux/Qt, V1.0.9 baseline) |
| Qt UI workflow and layout smoke tests | Passed on consolidated baseline |
| Local renderer integrity | Passed on consolidated baseline |
| V2.0.0 CI/CD | See live GitHub badges and Actions results |
| Native Windows session events, DPI and EXE acceptance | Full target verification pending |
| Current dependency vulnerability audit and character distribution rights | Review pending |

The recorded local verification concerns the consolidated source before the
V2.0.0 release metadata change; the live CI results are the current release
evidence.

No account, cloud API or network connection is intended for normal runtime.
Task data is stored locally and is not encrypted by DexMate.

## Character and distribution notice

This is an independent hobby project, not an official Marvel product.
Third-party character distribution rights have not been established. The
generated model is not a licensed Marvel asset. Review rights, licensing,
security and native Windows acceptance before publishing or distributing
character assets, previews or binaries. An existing code license does not
grant rights to third-party characters.
