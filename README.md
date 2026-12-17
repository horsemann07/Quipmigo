<p align="center">
  <img src="docs/images/dexmate-logo.png" alt="DexMate logo" width="380">
</p>

<h1 align="center">DexMate — Your Personal Desktop Companion</h1>
<p align="center"><strong>Work smarter. Laugh harder. Take a break.</strong></p>
<p align="center">
  <code>v1.0.5</code> · <code>Windows 10/11</code> · <code>Python 3.12</code> · <code>PySide6</code> · <code>SQLite</code> · <code>Offline runtime</code>
</p>
<p align="center">
  <a href="#feature-preview">Preview</a> · <a href="#features">Features</a> · <a href="#getting-started">Getting started</a> · <a href="#build-the-windows-executable">Build</a> · <a href="#roadmap">Roadmap</a>
</p>

DexMate is a lightweight-minded, local-first Windows desktop companion that combines animated 3D characters, entertaining reminders and everyday task management. It lives quietly in the system tray until it is needed. Then Spider-Man swings, crawls or jumps onto your desktop, delivers a joke, reacts to your response and leaves.

**Current edition:** Spider-Man. The first character is the foundation for a reusable, multi-character application. No cloud account or API key is required for the runtime.

## Feature preview

### Your desktop, with a twist

<img src="docs/images/desktop-performance.png" alt="DexMate running on Windows with Spider-Man and a visible comedy popup" width="100%">

*Actual Windows screenshot supplied during v1.0.1 runtime acceptance. Subsequent releases add graphical reminder cards, a compact task editor, configurable shortcuts and new app icons; the original text-based sidebar is retained in v1.0.5.*

### Signature 3D performances

| Web swing | Wall crawl and inward jump |
| :---: | :---: |
| <img src="docs/images/web-swing-demo.gif" alt="Spider-Man swinging on a web" width="420"> | <img src="docs/images/wall-crawl-demo.gif" alt="Spider-Man climbing the right edge and jumping inward" width="420"> |
| Fixed web anchor, momentum and landing | Edge-aware climbing, push-off and landing |

| Upside-down web descent | Right-edge jump |
| :---: | :---: |
| <img src="docs/images/web-descent.png" alt="Spider-Man descending from a web in the performance lab" width="420"> | <img src="docs/images/right-edge-jump.png" alt="Spider-Man jumping inward from the right edge" width="420"> |

*GIFs are sampled frames rendered by the actual offline animation playground, not real-time Windows FPS recordings. The still images show the original v0.3/v0.3.1 performance lab; these skills are reused by the desktop runtime.*

### Stay in control from the system tray

<p align="center">
  <img src="docs/images/tray-status.png" alt="Color-coded water, walking, morning and evening status" width="330">
  &nbsp;&nbsp;
  <img src="docs/images/tray-menu.png" alt="DexMate notification area menu with task and reminder actions" width="245">
</p>

*Actual v1.0.4 Windows tray menu and cropped status card. In v1.0.5 the same graphical card is also used for the custom hover summary where Windows exposes valid tray icon geometry. The standard tooltip remains a fallback.*

### Comedy Lab

<img src="docs/images/comedy-lab.png" alt="Offline comedy lab with language, category and humour filters" width="720">

*Actual browser capture of the bundled Comedy Lab. Rate jokes, filter categories and export feedback locally.*

## Features

| Feature | What DexMate does |
|---|---|
| 🕷️ 3D desktop companion | Generated Spider-Man character with 37 articulated joints, 21 motion clips, 13 signature entrances, expressive gestures and multiple exits. |
| 🎭 Entertainment | 540 unique active dialogue entries, including English/Hinglish jokes, meme-style banter, corporate humour, programming jokes and savage roasts. |
| 🗓️ Daily planning | Review pending tasks sorted by priority and due date; choose today's top 3 or 5 priorities. |
| 💧 Hydration | Configurable water reminder, 30 active minutes by default. |
| 🚶 Movement | Walking/stretching break after 60 continuous active minutes by default. |
| 🌙 Evening review | Review completed work and carry forward pending tasks; recover missed reviews after logout/shutdown. |
| ⚡ Quick task entry | Configurable global shortcut, compact form, clickable calendar, priority and status fields. |
| 📊 Live reminder controls | Real countdowns, last-shown timestamps, per-reminder pause/resume and interval timer reset. |
| 🖥️ Windows integration | Silent tray startup, transparent click-through character overlay, separate interactive reminder popup and multi-monitor selection. |
| 🎨 Appearance | Dark/light themes, color-coded reminder cards, graphical slider and supplied DexMate app/tray icons. |
| 🛡️ Local-first design | SQLite persistence, offline renderer, opt-in startup, backup, integrity checks and DND/fullscreen suppression. |

### Character skills

The character's movements are selected for compatible entrance, dialogue, reaction and exit sequences rather than simply moving a static image.

| # | Spider-Man skill | # | Spider-Man skill |
|---:|---|---:|---|
| 01 | Left-to-right web swing | 08 | Double-web slingshot |
| 02 | Right-to-left web swing | 09 | Running backflip |
| 03 | Upside-down web descent | 10 | Screen-edge peek |
| 04 | Superhero drop and landing | 11 | Ceiling crawl |
| 05 | Left-edge wall crawl | 12 | Run and slide |
| 06 | Right-edge wall crawl | 13 | Acrobatic entrance |
| 07 | Web zip | | |

The generated model uses weighted skinning, finger joints, mask lens controls, planar web-swing physics and contact approximations. These are developed animation prototypes, not professionally licensed Marvel artwork.

### Performance lifecycle

```mermaid
flowchart LR
    A[Reminder or manual trigger] --> B[Select compatible skill]
    B --> C[Entrance animation]
    C --> D[Reminder title + comedy]
    D --> E[Response or timeout]
    E --> F[Reaction and exit]
    F --> G[Hide overlay / idle]
```

A renderer watchdog and native popup fallback protect against a stalled performance. The character layer is designed to be click-through, with a separate interactive control card. Rendering stops when idle; the hidden rendering view is released after the configured internal idle period.

## Reminder behavior

| Reminder | Trigger / default | What happens |
|---|---|---|
| Morning planning | First active session of the day | Choose today's top 3 or 5 tasks. Add a new task directly if the list is empty. |
| Water | Every 30 active minutes (1–180 configurable) | Show a labeled hydration reminder and a randomized joke. |
| Walking / stretching | Every 60 continuous active minutes (1–240 configurable) | Suggest a short movement break; resets after prolonged inactivity or lock. |
| Evening review | Logout after 7 PM or any shutdown | Review completed tasks, add missed tasks and carry forward incomplete work. |
| Surprise me | Manual tray/dashboard action | Corporate jokes, programming humour, deadline banter, procrastination and random roasts. |

There is no forced evening popup at exactly 7 PM. Windows may terminate the application before an interactive shutdown review can finish, so DexMate saves qualifying pending reviews and reopens them next session. Use **Review before shutdown** from the tray for a deliberate interactive review.

Water pauses on inactivity, lock or sleep. Movement is estimated from Windows input-idle time, not measured posture or physical walking. The default inactivity threshold is five minutes. Automatic start with Windows must be enabled for first-login reminders without manual launch.

| Response | Result |
|---|---|
| Done | Completes the interval reminder; for daily workflows, opens planning/review and saves completion after confirmation. |
| Snooze | Retries after the configured snooze interval (five active minutes by default). |
| Dismiss / automatic dismissal | Ends the current reminder; morning/evening are saved as **Skipped** for their date and do not repeatedly return. Actual unfinished tasks stay unfinished. |
| Manual preview | Does not alter scheduled reminder records or timers. |

### Personalize your experience

| Setting | Default / options |
|---|---|
| Auto-dismiss | 10 seconds; configurable 0–30 seconds in one-second steps. **0 = wait for a manual response.** |
| Keyboard shortcut | `Ctrl + Alt + T`; choose supported modifier combination and A–Z, 0–9 or F1–F12. |
| Character entrance | Shuffle or choose one of 13 skills. |
| Animation speed | Half, normal or double speed. |
| Humour | Mixed, jokes/playful or roast/savage. |
| Language | English, Hinglish or mixed. |
| Do not disturb | Off by default; suppresses performances when enabled. |
| Fullscreen suppression | On by default. |
| Start with Windows | Optional, off until enabled. |

Hovering the tray icon shows the compact status card where supported; right-click gives actions and double-click opens the dashboard. Closing the dashboard returns it to the tray. If a custom shortcut cannot register, select another combination or use the tray's **Quick add task** action.

## Comedy library

| Dialogue category | Count | Runtime usage |
|---|---:|---|
| Water reminders | 50 | Water |
| Walking | 50 | Movement |
| Stretching | 50 | Movement |
| Morning greetings | 50 | Morning |
| Pending tasks | 50 | Evening |
| Procrastination | 50 | Surprise me |
| Deadlines | 50 | Surprise me |
| Corporate life | 50 | Surprise me |
| Programming | 50 | Surprise me |
| Random roasts | 50 | Surprise me |
| Done / Snooze / Dismiss reactions | 40 | Response reactions |
| **Total** | **540** | |

The original 500 supplied lines are preserved in `assets/comedy/user_500.txt`; 59 documented wording edits are recorded in `assets/comedy/v1_wording_changes.json`. Selection uses shuffled eligible pools and history to reduce repetition. The last five main categories are manual entertainment, not extra automatic reminder or activity-monitoring workflows.

> “Paani pee le, cactus nahi hai tu.”  
> “Your backlog has its own backlog.”  
> “It works on my machine. Ship my machine.”  
> “Salary credited. Motivation debited.”

For an offline review of the entire bank, open [Comedy Lab](playground/Comedy-Lab.html) locally in a browser. You can also open the [Spider-Man Performance Lab](playground/Spider-Man-Cinematic.html) to inspect individual skills. GitHub does not execute these HTML pages directly from the repository; download/open them locally.

## Getting started

### Prerequisites

- Windows 10/11 (Windows 11 was used for user acceptance).
- Python 3.12 x64 and the Windows Python launcher (`py`).
- Internet access for initial dependency installation; the application runtime is designed for offline use.
- PySide6 6.8.3, PyInstaller 6.12.0 and built-in SQLite. Setup installs the pinned requirements.

Open PowerShell in the project root (the directory containing `main.py`). Exit any old running DexMate instance before setup, updates or build.

```powershell
.\scripts\setup.cmd
.\scripts\test.cmd
.\scripts\diagnostics.cmd
.\scripts\run.cmd --show
```

Use the **Test a performance** controls first. Try the water reminder, left/right wall crawl, Done, Snooze, Dismiss and automatic exit. Then hide the dashboard to the tray and test the global task shortcut from another application.

| Command | Purpose |
|---|---|
| `.\scripts\run.cmd` | Silent tray launch |
| `.\scripts\run.cmd --show` | Open dashboard on startup |
| `.\scripts\run.cmd --demo` | Run one water reminder preview |
| `.\scripts\run.cmd --cpu --show` | CPU fallback if WebGL2 is unavailable; may be slower |
| `.\scripts\test.cmd` | Automated regression tests |
| `.\scripts\diagnostics.cmd` | Local runtime/dependency/integrity diagnostics |

The CMD scripts avoid PowerShell execution-policy problems. GPU rendering is preferred for smooth animation when supported.

## Build the Windows executable

Exit DexMate completely before rebuilding so the executable and Qt DLLs are not locked.

```powershell
.\scripts\build.cmd
.\output\portable\DexMate\DexMate.exe --show
```

Expected build output:

```text
output/
└── portable/
    └── DexMate/
        ├── DexMate.exe
        └── _internal/
```

Keep the whole portable folder together. Launch without `--show` for daily background use. The source project does not include a prebuilt, signed Windows installer.

If an earlier instance still holds files open, close it via the tray and confirm with `Get-Process DexMate -ErrorAction SilentlyContinue` before rebuilding. For startup problems, run ` .\scripts\run.cmd --show ` and inspect `%LOCALAPPDATA%\DexMate\dexmate.log` locally.

## Architecture

```mermaid
flowchart TB
    Tray[System tray / global shortcut] --> Host[Python + PySide6 desktop host]
    Dashboard[Dashboard / task forms] --> Host
    Host --> Scheduler[Reminder scheduler]
    Host --> Tasks[Task and planning service]
    Scheduler --> Tasks
    Tasks --> DB[(Local SQLite)]
    Host --> Renderer[Local Qt WebEngine renderer]
    Renderer --> Model[3D rig / motion / web physics]
    Renderer --> Comedy[Dialogue bank / selection]
    Host --> Overlay[Transparent character layer]
    Host --> Popup[Interactive reminder popup]
    Renderer --> Overlay
```

```text
DexMate/
├── main.py                  # Application entry and diagnostics
├── desktop/                 # Qt host, tray, UI, recovery, Windows integration
├── tasks/                   # SQLite store and reminder scheduler
├── src/                     # Character behaviour modules
├── assets/                  # Generated models, renderer, comedy, icons and UI assets
├── playground/              # Offline animation and comedy labs
├── tools/                   # Asset builders, verification and developer utilities
├── tests/                   # Automated regression tests
├── scripts/                 # Setup, run, test, diagnostics and Windows build
├── docs/                    # Acceptance notes, verification and README media
└── output/                  # Locally generated build artifacts (ignored by Git)
```

## Local data, privacy and security

Tasks, daily plans, review state and reminder metadata are stored in `%LOCALAPPDATA%\DexMate\tasks.sqlite3`. Settings and renderer history also remain local. Rebuilding the EXE does not normally remove your task database.

Create a backup using a new filename:

```powershell
.\scripts\run.cmd --backup "$env:USERPROFILE\Documents\DexMate-backup-v1.sqlite3"
```

DexMate uses input-idle duration, foreground-window geometry, session events and a registered global hotkey to manage interruptions. It does not intentionally collect keystroke content, screen captures, microphone/camera data or browsing history. Local renderer restrictions, integrity checks and parameterized SQL queries are included. The database is not encrypted by DexMate; backups contain private task data. The integrity manifest is not a publisher signature. See [SECURITY.md](SECURITY.md) for details.

## Verification and release status

| Verification | Status |
|---|---|
| Latest v1.0.5 source regression suite | **126/126 passed** (Linux environment; rerun for this README) |
| Windows Python and Qt setup | User confirmed in earlier release testing |
| Windows character rendering and visible dialogue | User confirmed working after v1.0.1 runtime fix |
| Runtime assets, scheduling, persistence and security logic | Automated checks included |
| Latest tray hover / icon behavior, Windows EXE and full native acceptance | Verify on target Windows system |
| Actual CPU/GPU/RAM use and dependency vulnerability audit | Not certified; local measurement/audit required |

Use the latest [tray and branding acceptance notes](docs/V1.0.5-TRAY-BRANDING.md) and [daily reminder hotfix notes](docs/V1.0.4-HOTFIX.md). The earlier branding notes describe the full dashboard logo; the final sidebar correction restores the original text heading while retaining the new icons elsewhere.

## Roadmap

DexMate follows a **T-shaped development strategy**: complete the shared application with one character before introducing more character-specific assets and skills.

| Release | Milestone |
|---|---|
| v0.3.1 | Spider-Man web physics and edge-crawling prototype |
| v0.5.0–v0.7.0 | Desktop integration, task management and automatic reminders |
| v0.8.0–v0.9.0 | Comedy overhaul, performance and security hardening |
| v1.0.0–v1.0.4 | Integrated Spider-Man edition, Windows fixes, controls and UI |
| **v1.0.5** | **Colorful tray hover and official DexMate branding; original text sidebar retained** |
| v1.1.0 (planned) | Po — Kung Fu Panda character package |
| Later | Additional characters, artistic refinement and further integrations |

## Character rights and distribution

DexMate is currently a personal development and testing project. The Spider-Man character is procedurally generated; third-party character distribution rights are not established. Spider-Man and other referenced franchises belong to their respective rights holders. This is not an official Marvel product. Review asset/character rights, dependency security, licensing and Windows acceptance before any public distribution. A public repository containing the character assets or previews should also undergo that review.

<p align="center"><strong>DexMate · Your desktop companion</strong><br>Built one character at a time.</p>
