<p align="center">
  <img src="docs/images/quipmigo-logo.png" width="360" alt="Quipmigo">
</p>

<h1 align="center">Quipmigo — Your Desktop Companion</h1>
<p align="center">A hobby project that makes everyday work a little more entertaining.</p>
<p align="center">
  <a href="https://github.com/horsemann07/quipmigo/actions"><img src="https://img.shields.io/github/check-suites/horsemann07/quipmigo/master?label=CI%2FCD%20%28master%29&logo=githubactions&logoColor=white" alt="CI/CD checks on master"></a>
  <a href="https://github.com/horsemann07/quipmigo/actions?query=branch%3Av2.1.0"><img src="https://img.shields.io/github/check-suites/horsemann07/quipmigo/v2.1.0?label=Release%20checks%20%28v2.1.0%29&logo=githubactions&logoColor=white" alt="V2.1.0 release check suites"></a>
  <a href="https://github.com/horsemann07/quipmigo/releases/latest"><img src="https://img.shields.io/github/v/release/horsemann07/quipmigo?label=Latest%20release&sort=semver&logo=github" alt="Latest published GitHub release"></a>
  <a href="https://github.com/horsemann07/quipmigo/tags"><img src="https://img.shields.io/github/v/tag/horsemann07/quipmigo?label=Latest%20tag&sort=semver&logo=git" alt="Latest Git tag"></a>
  <a href="https://github.com/horsemann07/quipmigo/blob/master/LICENSE"><img src="https://img.shields.io/github/license/horsemann07/quipmigo?label=Code%20license" alt="Repository code license"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v2.1.0-BD2B4A" alt="V2.1.0">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4" alt="Windows 10 and 11 target">
  <img src="https://img.shields.io/badge/macOS-15%20Beta-6B7280?logo=apple&logoColor=white" alt="macOS 15 beta target">
  <img src="https://img.shields.io/badge/Mac-ARM64%20%7C%20x86__64-8B5CF6" alt="Apple Silicon and Intel Mac targets">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12">
  <img src="https://img.shields.io/badge/PySide6-6.8.3-41CD52?logo=qt&logoColor=white" alt="PySide6 6.8.3">
  <img src="https://img.shields.io/badge/SQLite-Local%20storage-003B57?logo=sqlite&logoColor=white" alt="Local SQLite storage">
  <img src="https://img.shields.io/badge/Runtime-Offline-64748B" alt="Offline runtime">
</p>

<p align="center">
  <a href="#preview">Preview</a> · <a href="#features">Features</a> ·
  <a href="#quick-start">Quick start</a> · <a href="#release-and-ci-cd">Release &amp; CI/CD</a> ·
  <a href="#documentation">Documentation</a> · <a href="https://github.com/horsemann07/quipmigo/releases">Releases</a>
</p>

Quipmigo is a local-first desktop companion for Windows, with experimental
macOS support, built as a hobby project. Animated companions appear with English and Hinglish comedy,
hydration and movement reminders, daily planning, task deadlines and
end-of-day reviews. They return to the background when the performance ends.

V2.1.0 combines the three experimental character prototypes, a shared
reminder UI, a persistent performance engine and a shared cross-platform
architecture. Windows remains the primary release target; macOS 15 on Apple
Silicon and Intel is a beta build target pending successful native CI and
Mac acceptance testing.

## Preview

### Meet the desktop companions

| Spider-Man | Baby Yoda (Grogu) | Tom & Jerry |
|:---:|:---:|:---:|
| <img src="docs/images/v2.1.0/spider-man.png" alt="Spider-Man desktop companion preview" width="290"> | <img src="docs/images/v2.1.0/baby-yoda.png" alt="Baby Yoda desktop companion preview" width="290"> | <img src="docs/images/v2.1.0/tom-and-jerry.png" alt="Tom and Jerry desktop companions preview" width="290"> |
| 21 animation skills | 13 animation skills | 12 animated stories |

*Still captures of the existing V2.1.0 experimental character renderers in a Linux Qt CPU preview, on a neutral background. These are not native Windows screenshots. Third-party character distribution clearance remains pending.*

### Dashboard and task management

| Overview | Tasks |
|---|---|
| <img src="docs/images/current/overview.png" alt="Overview and countdowns" width="460"> | <img src="docs/images/current/tasks-dark.png" alt="Compact task list with highlighted selection" width="460"> |
| **Cream light theme** | **Daily schedule** |
| <img src="docs/images/current/tasks-cream.png" alt="Warm cream task workspace" width="460"> | <img src="docs/images/current/schedule.png" alt="Morning and evening trigger settings" width="460"> |

### Animation demonstrations

| Web swing prototype | Wall crawl prototype |
|---|---|
| <img src="docs/images/web-swing-demo.gif" alt="Web swing demonstration" width="460"> | <img src="docs/images/wall-crawl-demo.gif" alt="Edge crawl demonstration" width="460"> |

The dashboard screenshots show earlier Quipmigo Qt screens with synthetic tasks. The GIFs are historical animation demonstrations, not verified native Windows V2.1.0 captures.

| Tray status | Character controls |
|---|---|
| <img src="docs/images/current/tray-status.png" alt="Quipmigo tray status" width="300"> | <img src="docs/images/current/character.png" alt="Quipmigo character controls" width="460"> |

## What's new in V2.1.0

- **46 animation skills:** 21 Spider-Man entrances, 13 Baby Yoda skills and 12 Tom & Jerry story scenes.
- **Automatic performance:** randomized character, skill, playback speed, dialogue language and humour selection.
- **1,040 dialogue entries:** English and Hinglish, with a persistent seven-day cooldown on previously shown jokes.
- **Shared reminder cards:** consistent graphics, controls and colours, positioned beside the active character or above the duo when side space is limited.
- **Hydration tracking:** configurable serving size, daily intake, undo and full-window milestone celebration.
- **Task management:** project-based tasks, optional Markdown notes, priorities, due dates, daily planning and evening review.
- **macOS beta:** a shared platform layer, synthetic macOS session simulator, local application bundles and DMG/ZIP packaging configurations for Apple Silicon and Intel.
- **CI/CD improvements:** Windows and dual-architecture macOS build jobs, simplified issue templates, cancellation of stale branch/PR runs, seven-day artifact retention and matching release tag validation.
- **MIT license:** permissive licensing for project-owned code, subject to the separate notices below.

## Character collection

| Experimental character | Skills | Highlights |
|---|---:|---|
| Spider-Man | 21 | Web swings, edge crawling, web relay, rappel, rebound jumps, vaults, rolls, cartwheel and gestures |
| Baby Yoda (Grogu) | 13 | Floating pod, levitation, peek, walking, jump, meditation, cookie/water interactions and celebration |
| Tom & Jerry | 12 | Six water stories, two movement stories, morning, evening, deadline and task-completion scenarios |
| **Total** | **46** | Existing and expanded procedural animation prototypes |

Choose **Character → Performance controls** and select Automatic for character,
skill, playback speed, language and humour, or select your own preferences.
Automatic rotation uses persisted history; context-specific pools can be
smaller than the full character collection. Manual choices remain available.

## Features

| Area | Capability |
|---|---|
| Character | Transparent overlay, automatic rotation, contextual gestures, previews and exits |
| Comedy | 1,040 entries, English/Hinglish, playful/savage filters, seven-day repeat prevention |
| Tasks | All tasks / By project, notes, dates, priorities, completion, archive and search |
| Planning | Top 3 or 5 priorities, upcoming deadlines, morning planning and evening review |
| Break reminders | Configurable water intake, walking/stretching active-use timers, snooze and dismiss |
| Evening review | Schedule, review, snooze and deferral; explicit Review & lock on Windows |
| Appearance | Dark and warm cream themes, compact dashboard, common character-relative cards and tray status |
| Integration | Windows global shortcut and optional sign-in launch; macOS beta menu-bar actions, focused shortcut and manual Login Items |
| Cross-platform | Shared Qt dashboard, animations, SQLite tasks, reminders and a disposable macOS simulator |
| Privacy | Offline normal runtime, no account required |

The cooldown is based on normalized joke content, survives restarts while
the history is intact and applies across characters and filter changes.
If the compatible pool is exhausted or history cannot be saved, a neutral
reminder may appear; standard instructions and character setup phrases can
repeat. Manual skill previews are separate from scheduled reminders.

## Platform support

| Platform | Architecture | Support status | Package |
|---|---|---|---|
| Windows 10/11 | x64 | Primary release target | Setup.exe / Portable.zip |
| macOS 15 | Apple Silicon (arm64) | Experimental beta; native verification pending | DMG / ZIP (configured) |
| macOS 15 | Intel (x86_64) | Experimental beta; native verification pending | DMG / ZIP (configured) |

macOS uses the same application code, character renderers, reminder engine and
local SQLite storage. Global hotkeys, automatic login registration, explicit
system locking and full-screen suppression are not implemented on the Mac
beta. Workspace/session notifications are best effort, not guaranteed
pre-lock or pre-shutdown events. See the [macOS guide](docs/MACOS.md).

## Quick start

### Install on Windows (no Python or Git needed)

For a build cleared for distribution, get the **Quipmigo Windows x64 Setup** executable from [Releases](https://github.com/horsemann07/Quipmigo/releases). Double-click the installer,
follow the wizard, and launch Quipmigo from Start or the optional desktop shortcut.

When an update is available, exit Quipmigo and run the newer installer.
It reuses the same per-user installation and updates the bundled program
without uninstalling first. Your tasks and settings are stored separately
and survive updates and uninstall. No automatic update download or binary
delta patching is implemented. See the [installation guide](docs/INSTALLATION.md).

### Install on macOS (experimental beta)

Once the matching macOS build has succeeded and been cleared for distribution,
open [Releases](https://github.com/horsemann07/Quipmigo/releases) and select the
package for your Mac:

- Apple Silicon (M-series): `Quipmigo-v2.1.0-macOS-arm64-Beta.dmg`
- Intel: `Quipmigo-v2.1.0-macOS-x86_64-Beta.dmg`

Open the DMG, drag Quipmigo.app into Applications, then launch the app.
Alternatively, extract the matching Beta ZIP and copy Quipmigo.app into
Applications. A bundled app does not require Python or Git on the target Mac.

For an upgrade, quit Quipmigo and replace the existing app bundle. Local data is
stored separately in `~/Library/Application Support/Quipmigo` and is not
replaced by the application update.

The configured Mac packages are ad-hoc signed, not Developer ID signed or
notarized. Gatekeeper may reject downloaded beta binaries. Do not disable
Gatekeeper; use a trusted local build for development until distribution
signing and notarization are complete.

### Run from source — Windows (developers)

Install Python 3.12 x64 with the Windows Python launcher. Open PowerShell in the
repository root, exit any running Quipmigo instance, then run:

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
.\output\portable\Quipmigo\Quipmigo.exe --show
```

Keep the portable directory together. To create a standalone installer,
install [Inno Setup 6.3 or later](https://jrsoftware.org/isdl.php) once on the
Windows build machine, then run:

~~~powershell
.\scripts\installer.cmd
~~~

Output: output/installer/Quipmigo-v2.1.0-Windows-x64-Setup.exe.
The installer includes the portable Python/Qt runtime. The source archive
contains the installer definition and build scripts, not a precompiled
or digitally signed installer.

### Run from source — macOS (developers)

On a Mac with Python 3.12, run from the repository root:

```bash
PYTHON=python3.12 bash scripts/setup.sh
bash scripts/test.sh
bash scripts/run.sh --show
```

To build the native application bundle and the matching architecture's DMG/ZIP:

```bash
bash scripts/build.sh
open output/macos/Quipmigo.app
```

Outputs: `output/macos/Quipmigo.app` and `output/macos-release/`.
The package is built natively for the runner's architecture.

### Simulate macOS on Windows

```powershell
.\scripts\run.cmd --mock-macos --show
```

The simulator uses disposable data, synthetic session events and an adjustable
clock. It does not read your usual task database, modify Windows session state,
or verify native macOS rendering. Exit the simulator and run normally to return
to your real data.

## Documentation

| Document | Purpose |
|---|---|
| [Installation & upgrades](docs/INSTALLATION.md) | Windows setup, upgrade, migration and uninstall |
| [macOS beta guide](docs/MACOS.md) | Mac setup, DMG/ZIP packaging, simulation, limitations and acceptance checklist |
| [User guide](docs/USER-GUIDE.md) | Tasks, reminders, schedules, hydration, settings and backup |
| [Architecture](docs/ARCHITECTURE.md) | Modules, data flow, renderer and persistence |
| [Developer guide](docs/DEVELOPMENT.md) | Setup, dependency roles, scripts, builds and Git workflow |
| [Testing and release verification](docs/TESTING.md) | Automated checks and Windows acceptance; see macOS guide for Mac acceptance |
| [Troubleshooting](docs/TROUBLESHOOTING.md) | Runtime startup, rendering, shortcut, scheduling and build problems |
| [Roadmap](docs/ROADMAP.md) | Future character work and release planning |
| [Security and privacy](SECURITY.md) | Runtime controls, data handling and limitations |
| [Changelog](CHANGELOG.md) | Changes by release |
| [Documentation index](docs/README.md) | Current documents and historical archive |

## Release and CI-CD

| Release information | Location |
|---|---|
| Selected release version | **v2.1.0** |
| Latest published GitHub release | [Releases](https://github.com/horsemann07/quipmigo/releases/latest) |
| Version tags | [Tags](https://github.com/horsemann07/quipmigo/tags) |
| CI/CD checks and build logs | [GitHub Actions](https://github.com/horsemann07/quipmigo/actions) |
| V2.1.0 tag details | [v2.1.0 release](https://github.com/horsemann07/quipmigo/releases/tag/v2.1.0) |
| Technical release history | [Changelog](CHANGELOG.md) |

The dynamic badges at the top report master-branch and v2.1.0 check-suite
results, latest published release and latest version tag. They update from
GitHub rather than displaying a hardcoded passing state. Tag checks and release
details become available when that tag and its workflow runs are published.
The release badge is live; it does not assert that a release was successfully published.

The cross-platform workflow is configured to build and test Windows x64, macOS
Apple Silicon and macOS Intel on branch pushes, pull requests and manual
Actions runs. Qualifying version-tag pushes (or manual runs on a version tag)
create or update the corresponding release. The tag must match
`desktop.core.VERSION`. Artifacts and build logs are retained for seven days;
stale branch/PR runs are cancelled.

| CI/CD job | Runner | Output |
|---|---|---|
| Windows build and installer | `windows-2022` | Windows x64 installer, portable ZIP and checksums |
| macOS Apple Silicon beta | `macos-15` | arm64 DMG, ZIP and checksums |
| macOS Intel beta | `macos-15-intel` | x86_64 DMG, ZIP and checksums |
| Windows release | `ubuntu-latest` | Tagged draft release or asset update |
| macOS release attachment | `ubuntu-latest` | Attach verified beta packages to the same tagged release |

The Windows release job is independent of macOS build failures. Both Mac
matrix builds must succeed before their packages are attached to the same
version-tag release. Branch/PR builds upload artifacts only; they do not
publish new releases. Review actual workflow results and distribution rights
before publishing a draft.

Configured release asset names (actual availability depends on passing CI):

```text
Quipmigo-v2.1.0-Windows-x64-Setup.exe
Quipmigo-v2.1.0-Windows-x64-Portable.zip
Quipmigo-v2.1.0-macOS-arm64-Beta.dmg
Quipmigo-v2.1.0-macOS-arm64-Beta.zip
Quipmigo-v2.1.0-macOS-x86_64-Beta.dmg
Quipmigo-v2.1.0-macOS-x86_64-Beta.zip
SHA256.txt
SHA256-macOS-arm64.txt
SHA256-macOS-x86_64.txt
```

### Verification

| Check | Recorded status |
|---|---|
| Source regression tests | **224/224 passed** on the locally merged V2.1.0 macOS beta patch (Linux/Qt offscreen) |
| Qt UI smoke | Dashboard, capability controls, tasks and hydration checked offscreen; earlier character previews and reminder placement checked separately |
| macOS simulator | Passed synthetic daily events and active-time water reminder checks; renderer stubbed |
| macOS application build and DMG/ZIP | CI configured; native build and package output not yet verified |
| macOS native integration | Mac acceptance, Retina/overlay, notifications, code signing and notarization pending |
| Local renderer integrity | Passed after reviewed animation/anchor changes |
| Windows installer compile and smoke | See live Windows CI; native installer execution still needs acceptance |
| V2.1.0 CI/CD | See live GitHub badges and Actions results |
| Native Windows session events, DPI and EXE acceptance | Full target verification pending |
| Current dependency vulnerability audit and character distribution rights | Review pending |

These are recorded checks of the locally merged feature baseline, not a fresh verification of the exact current GitHub release commit. Native Windows and macOS builds, actual installer execution, session events, display/DPI/Retina behavior, signing and distribution readiness remain separate acceptance gates.

No account, cloud API or network connection is intended for normal runtime.
Task data is stored locally and is not encrypted by Quipmigo.

## License

Project-owned source code and documentation are licensed under the
[MIT License](LICENSE). See [third-party notices](THIRD-PARTY-NOTICES.md) for
assets, characters, dependencies and other separately licensed material.

MIT permits commercial and non-commercial use, modification and
redistribution of the covered software, subject to its copyright and
license-notice requirements. It does not grant rights to third-party
characters, artwork, trademarks or other intellectual property.

## Character and distribution notice

Quipmigo is an independent hobby project, not an official Marvel,
Lucasfilm, Disney or Warner Bros. product. The in-project character
representations are experimental procedural prototypes. Rights to publish
or redistribute the third-party character representations, previews and
bundled assets have not been established. Do not assume that changing the
source-code license clears those rights. Review third-party rights before
publishing or distributing character-inclusive builds.
