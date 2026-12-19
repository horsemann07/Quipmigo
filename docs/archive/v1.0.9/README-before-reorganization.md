<p align="center">
  <img src="../../images/dexmate-logo.png" alt="DexMate logo" width="380">
</p>

<h1 align="center">DexMate — Your Personal Desktop Companion</h1>
<p align="center"><strong>Work smarter. Laugh harder. Take a break.</strong></p>
<p align="center">
  <code>v1.0.9</code> · <code>Windows 10/11</code> · <code>Python 3.12</code> · <code>PySide6</code> · <code>SQLite</code> · <code>Offline runtime</code>
</p>
<p align="center">
  <a href="#feature-preview">Preview</a> · <a href="#features">Features</a> · <a href="#getting-started">Getting started</a> · <a href="#build-the-windows-executable">Build</a> · <a href="#roadmap">Roadmap</a>
</p>

DexMate is a lightweight-minded, local-first Windows desktop companion that combines animated 3D characters, entertaining reminders and everyday task management. It lives quietly in the system tray until it is needed. Then Spider-Man swings, crawls or jumps onto your desktop, delivers a joke, reacts to your response and leaves.

**Current edition:** Spider-Man. The first character is the foundation for a reusable, multi-character application. No cloud account or API key is required for the runtime.

## What's new in v1.0.9

- Task selection has a strong full-row highlight, persistent selection when refreshing, and a selected-task label. Priority, status and Today values are centered under their headers.
- Character controls share a consistent label column; Diagnostics moves to the bottom of the sidebar. Tray status stays on hover, while right-click shows essential actions only.
- Evening review has no auto-dismiss. Choose Review, Snooze or Next lock/shutdown. Deferral is persistent and is rearmed on the next observed lock/sign-out/shutdown, not a periodic retry.
- **Review & lock** (Overview or tray) opens the eligible review *before* requesting the Windows lock. Save & lock, Snooze & lock, Defer & lock or Cancel lock. The same controlled lock does not immediately release a deferral. Normal Win+L cannot be intercepted or delayed; observed normal lock/end-session notifications queue the review for the next active session.
- Includes the v1.0.8 Windows startup hotfix. Existing schema 3 data, dependencies, character and comedy are retained.

| Selected task | Character controls |
|---|---|
| <img src="../../images/v1.0.9/tasks-selected.png" width="460" alt="Highlighted selected task"> | <img src="../../images/v1.0.9/character.png" width="460" alt="Aligned character controls"> |
| **Evening reminder** | **Review before lock** |
| <img src="../../images/v1.0.9/evening-popup.png" width="300" alt="Evening reminder buttons"> | <img src="../../images/v1.0.9/review-and-lock.png" width="460" alt="Review before Windows lock"> |

*Native Qt headless captures with synthetic tasks; Windows native event and lock delivery require local verification.*

## What's new in v1.0.8

- Compact two-column overview with distinct reminder colors, task metrics and a fixed-proportion water bottle beside native numeric labels. The reminder artwork retains its aspect ratio.
- Task page has a compact project toolbar, clear tabs and aligned filters, with the table using remaining space.
- Settings are split into Break timers, Daily schedule and General tabs. Set morning and evening times with hour/minute spin controls and select any combination of supported triggers.
- Morning defaults to 10:00 AM and start/sign-in, unlock or sleep resume. Earlier selected events arm planning for that calendar day, which waits until the chosen time. Select Time reached while active for daily time-only scheduling.
- Evening defaults to 7:00 PM and lock, sign-out or shutdown/restart. Only events at or after the selected time qualify. Optionally choose active-time, startup, unlock or resume. A lock/end-session event queues one durable review for the next active session; no system shutdown is blocked.
- Existing settings, projects, tasks, joke rotation, hydration records, animations and database schema 3 are preserved. No GitHub workflow changes.

### Native UI previews

| Overview | Daily schedule |
|---|---|
| <img src="../../images/v1.0.8/overview.png" width="460" alt="Compact overview with colored reminder cards and water gauge"> | <img src="../../images/v1.0.8/schedule.png" width="460" alt="Daily schedule with clocks and conditions"> |
| **Tasks by project** | **Break timers** |
| <img src="../../images/v1.0.8/projects.png" width="460" alt="Compact project task table"> | <img src="../../images/v1.0.8/breaks.png" width="460" alt="Break timer settings"> |

*Actual headless native Qt captures using synthetic data. Windows tray, session/power notifications and native overlay still need local acceptance.*

## What's new in v1.0.7

- Larger original, resolution-independent illustrations at the top of every reminder card: water bottle, walking and stretching figures, sunrise/task checklist, moon/review checklist, calendar/clock and entertainment.
- Water amount per Done is configurable in Settings (example/default: 250 mL per serving, not a recommended amount). Scheduled Done records that amount exactly once. Snooze, Dismiss, automatic dismissal and manual previews do not log water.
- Live local daily water totals in millilitres and litres, with a bottle illustration that fills using a 1 L visual scale. The scale repeats per litre, while the numeric total continues increasing; it is not a prescribed daily intake target.
- Every non-water reminder shows a compact water summary. Evening review shows the total for the actual review date, including recovered reviews from a previous day.
- Dashboard water log and Undo last log controls for water consumed outside automatic reminders and corrections.
- Database schema 3 adds a water log table without changing existing task, project, plan, review, skip or deadline records. Existing settings and joke history are retained. No changes to character animations, dialogue bank, reminder timing or GitHub workflow.

### Updated reminder artwork

| Water before logging | Water after one confirmed 250 mL entry |
|---|---|
| <img src="../../images/v1.0.7/water-empty.png" width="365" alt="Empty bottle and zero recorded water"> | <img src="../../images/v1.0.7/water-quarter-recorded.png" width="365" alt="Quarter-full bottle and 0.25 litre recorded"> |

| Walking and stretching | Evening with daily water total |
|---|---|
| <img src="../../images/v1.0.7/movement.png" width="365" alt="Walking and stretching figures"> | <img src="../../images/v1.0.7/evening.png" width="365" alt="Evening review illustration and water summary"> |

*Actual Qt captures from a Linux headless smoke test with synthetic water entries; Windows appearance and rendering acceptance are pending.*

## What's new in v1.0.6

- Color-coded reminder graphics for water, walking, morning, evening, entertainment and deadlines.
- Two task views: **All tasks** and **By project**, with project creation, assignment, renaming, removal and shared filters/sorting.
- Deadline alerts for unfinished tasks due today, within the next three calendar days, or overdue. The morning reminder and planner include those deadlines; new deadline alerts are deduplicated by task, due date and local day.
- Today's date is highlighted in the date picker. Past dates are faded but can still be selected.
- Desktop-owned persistent joke rotation across app restarts and renderer reloads. Existing characters, motion clips, 540 dialogue entries, timer settings and daily workflows are retained.

**Upgrading:** Exit DexMate, back up the existing local data folder, and replace the source files. The first launch upgrades the database to schema 3 without deleting existing tasks, plans, reviews or deadline notices. Existing tasks start under **Unassigned**; use **Edit / move** to assign a project. Removing a project keeps its tasks under Unassigned. Do not downgrade to v1.0.6 or earlier using the migrated schema 3 database; restore a pre-upgrade backup instead.

## Feature preview

### Project-based task management

| All tasks | By project |
|---|---|
| <img src="../../images/v1.0.6/all-tasks.png" alt="All tasks with project names and deadline indicators" width="450"> | <img src="../../images/v1.0.6/project-tasks.png" alt="Tasks filtered to one selected project" width="450"> |

| Quick add with project | Calendar highlighting today |
|---|---|
| <img src="../../images/v1.0.6/quick-task.png" alt="Compact quick task entry with project selection" width="400"> | <img src="../../images/v1.0.6/calendar.png" alt="Calendar with faded elapsed dates, green today and distinct selected date" width="400"> |

### Graphical reminders

| Water | Walking |
|---|---|
| <img src="../../images/v1.0.6/water-popup.png" alt="Water popup with glass of water graphic" width="400"> | <img src="../../images/v1.0.6/movement-popup.png" alt="Walking popup with walking figure graphic" width="400"> |

| Morning with deadlines | Evening |
|---|---|
| <img src="../../images/v1.0.6/morning-popup.png" alt="Morning popup with a deadline summary" width="400"> | <img src="../../images/v1.0.6/evening-popup.png" alt="Evening popup with moon icon" width="400"> |

*New v1.0.6 images are actual Qt widget captures with synthetic sample tasks on the Linux test host; they are not Windows animation captures.*


### Your desktop, with a twist

<img src="../../images/desktop-performance.png" alt="DexMate running on Windows with Spider-Man and a visible comedy popup" width="100%">

*Actual Windows screenshot supplied during v1.0.1 runtime acceptance. Subsequent releases add graphical reminder cards, a compact task editor, configurable shortcuts and new app icons; the original text-based sidebar is retained in v1.0.5.*

### Signature 3D performances

| Web swing | Wall crawl and inward jump |
| :---: | :---: |
| <img src="../../images/web-swing-demo.gif" alt="Spider-Man swinging on a web" width="420"> | <img src="../../images/wall-crawl-demo.gif" alt="Spider-Man climbing the right edge and jumping inward" width="420"> |
| Fixed web anchor, momentum and landing | Edge-aware climbing, push-off and landing |

| Upside-down web descent | Right-edge jump |
| :---: | :---: |
| <img src="../../images/web-descent.png" alt="Spider-Man descending from a web in the performance lab" width="420"> | <img src="../../images/right-edge-jump.png" alt="Spider-Man jumping inward from the right edge" width="420"> |

*GIFs are sampled frames rendered by the actual offline animation playground, not real-time Windows FPS recordings. The still images show the original v0.3/v0.3.1 performance lab; these skills are reused by the desktop runtime.*

### Stay in control from the system tray

<p align="center">
  <img src="../../images/tray-status.png" alt="Color-coded water, walking, morning and evening status" width="330">
  &nbsp;&nbsp;
  <img src="../../images/tray-menu.png" alt="DexMate notification area menu with task and reminder actions" width="245">
</p>

*Actual v1.0.4 Windows tray menu and cropped status card. In v1.0.5 the same graphical card is also used for the custom hover summary where Windows exposes valid tray icon geometry. The standard tooltip remains a fallback.*

### Comedy Lab

<img src="../../images/comedy-lab.png" alt="Offline comedy lab with language, category and humour filters" width="720">

*Actual browser capture of the bundled Comedy Lab. Rate jokes, filter categories and export feedback locally.*

## Features

| Feature | What DexMate does |
|---|---|
| 🕷️ 3D desktop companion | Generated Spider-Man character with 37 articulated joints, 21 motion clips, 13 signature entrances, expressive gestures and multiple exits. |
| 🎭 Entertainment | Persistent no-repeat rotation of 540 active dialogue entries, including English/Hinglish jokes, meme-style banter, corporate humour, programming jokes and savage roasts. |
| 📁 Projects | Add and rename projects, assign or move tasks, switch between All tasks and By project, filter and sort. |
| ⏰ Deadline alerts | Overdue, due today and due within the next three calendar days; morning summary and deduplicated standalone alerts. |
| 🗓️ Daily planning | Review pending tasks sorted by priority and due date; choose today's top 3 or 5 priorities. |
| 💧 Hydration | Configurable water reminder, 30 active minutes by default; configurable per-serving amount, daily mL/L log and dynamic bottle scale. |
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
| Morning planning | 10 AM or later after start/sign-in, unlock or resume by default; time and conditions configurable | Choose today's top 3 or 5 tasks. Add a task if the list is empty; check the deadline summary. |
| Water | Every 30 active minutes (1–180 configurable) | Show the current daily total, illustrated bottle and a non-repeating joke. Scheduled Done records one configured serving. |
| Walking / stretching | Every 60 continuous active minutes (1–240 configurable) | Suggest a short movement break; resets after prolonged inactivity or lock. |
| Evening review | Lock, logout or shutdown/restart at or after 7 PM by default; time and conditions configurable | Review completed tasks, add missed tasks and carry forward incomplete work. |
| Deadline alert | Unfinished active task due within three days or overdue; morning handled/disabled or no new session that day | Native popup with View tasks and Dismiss. Suppressed in DND, lock, inactivity and fullscreen (if enabled). |
| Surprise me | Manual tray/dashboard action | Corporate jokes, programming humour, deadline banter, procrastination and random roasts. |

Set both times and triggers under **Settings → Daily schedule**. Selected conditions are alternatives (OR). Morning start, unlock and resume events before the selected time arm that day's reminder; a new event is needed on the next day unless Time reached while active is selected. Evening events qualify at or after the selected time; enable Time reached while active to show the review automatically at that time, when available. If no conditions are selected, automatic daily scheduling is disabled. A saved or skipped daily review does not reappear for the same date.

Windows may already have locked the desktop or be terminating the application when lock, sign-out or shutdown notifications arrive. DexMate persists qualifying requests without delaying Windows, and shows them next active session. Shutdown requests may qualify even if Windows later cancels shutdown. A shutdown cannot show a reminder while the computer is off. **Review now** opens an immediate interactive review. Use **Review & lock** to initiate a lock yourself from DexMate after choosing a review action (when eligible). Normal Win+L is never intercepted or delayed. Enable **Start at Windows sign-in** for unattended startup reminders; DexMate cannot observe events while it is not running. Selecting session-based morning triggers requires a qualifying event observed by the running app that day.

Water pauses on inactivity, lock or sleep. Movement is estimated from Windows input-idle time, not measured posture or physical walking. The default inactivity threshold is five minutes. Automatic start with Windows must be enabled for first-login reminders without manual launch.

| Response | Result |
|---|---|
| Done | Completes the interval reminder; for daily workflows, opens planning/review and saves completion after confirmation. |
| Snooze | Retries after the configured snooze interval (five active minutes by default). |
| Dismiss / automatic dismissal | Ends other reminders; morning is marked skipped for the date. Evening never auto-dismisses. Use Skip today in the review dialog to skip explicitly. |
| Next lock/shutdown (evening) | Persistently defer the review until a later observed lock, sign-out or shutdown; no task status changes. |
| Manual preview | Does not alter scheduled reminder records, timers or water logs. |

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

The original 500 supplied lines are preserved in `assets/comedy/user_500.txt`; 59 documented wording edits are recorded in `assets/comedy/v1_wording_changes.json`. Desktop selection now uses one persisted history of dialogue IDs in `comedy-history.json`. Each eligible pool is exhausted before reuse; after that the least recently used entry is selected. The same chosen ID is used by the renderer and native fallback. Language/humour filters reduce pool size; small response pools can cycle sooner, and repeated snoozes may intentionally narrow the pool. History begins fresh on upgrade. Manual previews consume joke entries but do not change reminder timers or task state. The last five main categories are manual entertainment, not extra automatic reminder or activity-monitoring workflows.

> “Paani pee le, cactus nahi hai tu.”  
> “Your backlog has its own backlog.”  
> “It works on my machine. Ship my machine.”  
> “Salary credited. Motivation debited.”

For an offline review of the entire bank, open [Comedy Lab](../../../playground/Comedy-Lab.html) locally in a browser. You can also open the [Spider-Man Performance Lab](../../../playground/Spider-Man-Cinematic.html) to inspect individual skills. GitHub does not execute these HTML pages directly from the repository; download/open them locally.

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

## Track your water

Open **Settings → Break timers → Amount per Done** and enter the amount you normally drink at each confirmation, in mL. This setting only controls the amount recorded; DexMate does not prescribe how much water to drink. A reminder snapshots the amount when it starts, so changing the setting does not alter a serving that is already displayed.

| Example after pressing Done | Cumulative total |
|---|---|
| 1 confirmed 250 mL serving | 250 mL / 0.25 L |
| 2 | 500 mL / 0.5 L |
| 3 | 750 mL / 0.75 L |
| 4 | 1,000 mL / 1 L |
| 5 | 1,250 mL / 1.25 L |

Only a scheduled water reminder's Done or the explicit dashboard **Log water** action records water. Snooze, Dismiss, timeout and manual animation previews record nothing. Use **Undo** to remove the most recent entry for today if you made a mistake. Totals follow local calendar dates, start at zero on a new day, retain prior-day history, and survive restarting DexMate. The evening reminder and its review dialog show the recorded amount for the review date. The actual amount is an estimate based on your confirmations, not a sensor measurement.

## Organize your tasks

Open **Tasks** and choose either **All tasks** or **By project**. The project tab lets you add, rename or remove projects, and shows per-project pending and active counts. **New task** preselects the current project; **Edit / move** changes the project of an existing task. Both tabs support task/project-name search, priority, status, due-date filtering, sorting, archived tasks and today's selected tasks.

### Deadline handling

| Dates (relative to today) | Treatment |
|---|---|
| Past due | Red overdue flag and deadline reminder |
| Today | Due today flag |
| Tomorrow through +3 days | Upcoming flag |
| +4 days or later, no due date, completed/archived | Not eligible for deadline reminders |

The morning planner always shows the full list of relevant deadlines, independently of the top 3/5 priority selections. The popup shows up to three task names and a count of the remainder. When the morning reminder displays, eligible tasks are recorded as shown for that day. A later new or rescheduled deadline can generate an additional native card. Select **View tasks** to open the combined overdue/upcoming view. Dismiss does not complete any task. A persistent record prevents a standalone popup from repeating a task/due-date pair the same day, including after a restart. Reminders require an active Windows session and the application to be running.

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
    Host --> Comedy[Persistent dialogue selector]
    Comedy --> Renderer
    Comedy --> Popup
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

Tasks, projects, daily plans, review state, water log and reminder metadata are stored in `%LOCALAPPDATA%\DexMate\tasks.sqlite3`. Settings, dialogue ID history and renderer history also remain local. Rebuilding the EXE does not normally remove your task database.

Create a backup using a new filename:

```powershell
.\scripts\run.cmd --backup "$env:USERPROFILE\Documents\DexMate-backup-v1.sqlite3"
```

DexMate uses input-idle duration, foreground-window geometry, session events and a registered global hotkey to manage interruptions. It does not intentionally collect keystroke content, screen captures, microphone/camera data or browsing history. Local renderer restrictions, integrity checks and parameterized SQL queries are included. The database is not encrypted by DexMate; backups contain private task data. The integrity manifest is not a publisher signature. See [SECURITY.md](../../../SECURITY.md) for details.

## Verification and release status

| Verification | Status |
|---|---|
| Latest v1.0.9 source regression suite | **165/165 passed** (Linux test environment, including native Qt widgets) |
| Windows Python and Qt setup | User confirmed in earlier release testing |
| Windows character rendering and visible dialogue | User confirmed working after v1.0.1 runtime fix |
| Native Qt project/deadline workflow | Passed with synthetic data in a headless Linux Qt smoke test |
| Water logging, reminders and dynamic artwork | Passed with synthetic data in a headless Qt smoke test; actual WebEngine display mocked for this flow |
| Renderer ID selection | All 540 eligible IDs verified with Node; HTML integrity and JS syntax passed |
| Full browser animation smoke | Not run successfully: Chromium executable unavailable on test host |
| Runtime assets, scheduling, persistence and security logic | Automated checks included |
| Latest tray hover / icon behavior, Windows EXE and full native acceptance | Verify on target Windows system |
| Actual CPU/GPU/RAM use and dependency vulnerability audit | Not certified; local measurement/audit required |

Use the [v1.0.9 acceptance checklist](V1.0.9-ACCEPTANCE.md), [v1.0.8 acceptance checklist](../v1.0.8/V1.0.8-ACCEPTANCE.md), [v1.0.7 acceptance checklist](../v1.0.7/V1.0.7-ACCEPTANCE.md) and [v1.0.6 acceptance checklist](../v1.0.6/V1.0.6-ACCEPTANCE.md) for local verification. Earlier [tray and branding acceptance notes](../v1.0.5/V1.0.5-TRAY-BRANDING.md) and [daily reminder hotfix notes](../v1.0.4/V1.0.4-HOTFIX.md). The earlier branding notes describe the full dashboard logo; the final sidebar correction restores the original text heading while retaining the new icons elsewhere.

## Roadmap

DexMate follows a **T-shaped development strategy**: complete the shared application with one character before introducing more character-specific assets and skills.

| Release | Milestone |
|---|---|
| v0.3.1 | Spider-Man web physics and edge-crawling prototype |
| v0.5.0–v0.7.0 | Desktop integration, task management and automatic reminders |
| v0.8.0–v0.9.0 | Comedy overhaul, performance and security hardening |
| v1.0.0–v1.0.4 | Integrated Spider-Man edition, Windows fixes, controls and UI |
| v1.0.5 | Colorful tray hover and DexMate branding; original text sidebar retained |
| v1.0.6 | Project-based tasks, deadline notifications, reminder graphics and persistent comedy rotation |
| **v1.0.9** | **Selection, alignment, compact tray and explicit review-before-lock** |
| v1.0.8 | Compact desktop UI and configurable daily times/session conditions |
| v1.0.7 | Larger reminder artwork, water logging and walking/stretching redesign |
| v1.1.0 (planned) | Additional original or rights-cleared character package |
| Later | Additional characters, artistic refinement and further integrations |

## Character rights and distribution

DexMate is currently a personal development and testing project. The Spider-Man character is procedurally generated; third-party character distribution rights are not established. Spider-Man and other referenced franchises belong to their respective rights holders. This is not an official Marvel product. Review asset/character rights, dependency security, licensing and Windows acceptance before any public distribution. A public repository containing the character assets or previews should also undergo that review.

<p align="center"><strong>DexMate · Your desktop companion</strong><br>Built one character at a time.</p>
