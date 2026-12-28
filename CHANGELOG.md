# Changelog

## V2.1.0 — Character expansion and intelligent reminders

- Expand Spider-Man to 21 animation skills; add 13 experimental Baby Yoda skills and 12 Tom & Jerry stories (46 total).
- Add persistent automatic character, skill, speed, language and humour rotation.
- Use the expanded 1,040-entry dialogue bank and seven-day cooldown across characters and filter changes, with a neutral fallback when no compatible joke is available.
- Unify reminder graphics and controls; anchor cards near the active character or duo, within available monitor space.
- Preserve local tasks, project notes, hydration tracking and daily review behaviour.
- Simplify issue templates, cancel stale branch/PR runs and retain CI artifacts for seven days.
- Adopt the MIT License for project-owned code and documentation, subject to separate third-party notices.
- Reconstructed feature baseline: 208 source tests passed; all three character reminder flows and 12 duo stories checked offscreen. Exact release commit and native Windows/macOS acceptance remain to be verified.

## V2.0.0 — Quipmigo rebrand and Windows installer source

- Apply the approved smiling, winking Q logo to the executable, window, tray, README and refreshed Qt screenshots.
- Synchronize the internal runtime version and Windows metadata with V2.0.0.
- Add a per-user Inno Setup installer definition, Start menu/optional desktop shortcuts, stable upgrade identity and running-app protection.
- Keep local user data outside installed binaries. First launch imports previous DexMate task database, settings and comedy history without overwriting existing data.
- Extend Windows CI to build installer and portable ZIP, calculate hashes, test reinstall/uninstall and create a draft release only on new matching tags.
- 174 source tests and four Qt UI smoke tests passed locally. Windows installer compilation and install acceptance remain pending. Existing Git tags are unchanged.

## V1.0.9 — Documentation organization (no runtime change)

- Separate the project overview, user instructions, architecture, development/build, verification, troubleshooting and roadmap.
- Move historical checklists, reports and hotfix notes to versioned archives; preserve prior release history.
- Refresh the documentation for the consolidated 1.0.9 task UI, cream theme and daily schedule.
- Preserve runtime, dependencies, scripts, database schema and application version. V2.0 remains planned.

## V1.0.9 — Consolidated task UI, theme and schedule patch

- Includes all V1.0.6–V1.0.9 changes and startup hotfix.
- Task workspace uses compact filters, aligned columns, priority/status badges and full-row selection; Light uses a warm cream palette.
- Time reached while active is first in both daily schedules; evening retains only active-time, lock, sign-out and shutdown/restart.
- Retired evening entry triggers are removed during settings load without changing valid choices, clock thresholds or stored reviews.
- 166 source tests and Qt offscreen smoke tests passed. Native Windows acceptance remains pending.
- No version bump. See [original consolidation notes](docs/archive/v1.0.9/V1.0.9-CONSOLIDATED.md) and [current user guide](docs/USER-GUIDE.md).

## V1.0.9 — Task selection and evening review

- Full-row task selection highlighting and selected-task status.
- Aligned character controls, Diagnostics at bottom, minimal right-click tray.
- No auto-dismiss for evening review; add durable Next lock/shutdown deferral and manual snooze.
- Explicit Review & lock command requests the normal Windows lock only after the user's decision, and never intercepts Win+L. Normal Windows lock/shutdown queues eligible review for next active session.
- Additive deferral table; existing schema version 3 data retained.
- Includes native event startup hotfix from v1.0.8.
- 165 regression tests and native Qt UI smokes passed on Linux with mock Windows lock calls; Windows acceptance pending.

## V1.0.8 — Compact UI and configurable daily reminders

- Redesign overview with a two-column layout, fixed-proportion hydration gauge, native labels and distinct reminder cards.
- Tighten task tabs, project controls, filters and task table sizing.
- Split Settings into three tabs; add analog/digital time controls and configurable trigger checkboxes.
- Morning default: 10:00 AM after start/sign-in, unlock or resume; earlier qualifying events arm the reminder. Evening default: 7:00 PM for lock, sign-out or shutdown/restart; selectable active-time, startup, unlock and resume triggers.
- Listen for Windows resume-from-sleep notifications, queue end-session reviews durably, respect existing skip/save/deduplication logic. Windows is never blocked from locking or shutting down.
- Retain schema 3, existing user data and character/comedy assets.
- 155 source tests and native Qt layout/workflow smokes passed. Windows acceptance remains pending.

## V1.0.7 — Illustrated reminders and water tracking

- Replace the small-only popup graphics with larger, original illustrated scenes.
- Add a configurable water amount (250 mL initial setting), daily mL/L totals, and a data-driven bottle illustration.
- Confirm one serving only on actual scheduled water Done; ignore manual preview, Snooze, Dismiss and timeout. Preserve prior-day totals; make repeated callbacks idempotent.
- Show daily water total on other reminder cards and the evening review date's total in the review dialog.
- Add explicit dashboard Log water and Undo last log controls.
- Use both walking and stretching figures and update native movement labels.
- Migrate SQLite schema 2 to 3 additively. Retain prior project, deadline, joke and animation behavior.
- 142 regression tests passed; Qt water flow, dark/light artwork and prior task/deadline smoke tests passed. Windows native acceptance remains pending.

## V1.0.6 — Projects, reminders and comedy rotation

- Add small graphical badges for reminder popups, reminder cards and tray status.
- Rotate every eligible dialogue before reuse; persist selection across application restarts.
- Add project CRUD, task assignment/move, All tasks and By project views with shared filters and sort.
- Add three-day deadline window, overdue/today/upcoming labels, morning summary and once-per-day standalone deadline notices for newly eligible tasks.
- Highlight today in the calendar and fade previous dates (still selectable), with improved weekday contrast.
- Migrate existing database atomically to schema 2; preserve existing tasks, daily plans, reviews, archived items and skip records.
- Keep existing animations and 540 dialogue entries unchanged; update runtime integrity seal and protect renderer line endings on Git checkout.
- 136 source regression tests passed, native Qt workflow smoke test passed; Windows native/PyInstaller and full browser animation acceptance remain pending.

## V1.0.5
- Use supplied DexMate logo in dashboard, tray, windows and rebuilt EXE.
- Add non-activating graphical hover summary with native fallback.
- Preserve animations, reminders and daily skip logic.

## V1.0.4
- Fix Qt event method shadowing and persist daily reminder skips.
- Retain V1.0.3 UI.

## V1.0.3
- UI polish, calendar button, task creation in planning/review, graphical tray summary and timeout slider.


## 1.0.2 — Usability & reminder controls

- Add live scheduler countdowns, daily planning/review status, last-shown timestamps and tray tooltip.
- Independent pause/resume; interval reset clears snooze/retry for only that reminder.
- Configurable global hotkey; default Ctrl+Alt+T and explicit registration status.
- Auto-dismiss 0–30 seconds; zero disables dismissal, not renderer watchdog.
- Consolidate UTF-8, absolute build paths and V1.0.1 runtime recovery. Renderer unchanged.
- 108 Python tests passed in Linux; Windows UI, shortcut and executable still require local verification.

## 1.0.0 — Spider-Man source release
- 500 user-supplied one-liners (441 verbatim, 59 documented wording edits), 40 retained responses; 540 active entries.
- Ten source categories preserved; 5 active event pools and 3 response pools. No new automatic triggers.
- Extended shuffle history to 1,024 entries, consistent Python/JS cycle handling, new browser history key.
- Updated offline Comedy Lab; updated runtime integrity and CSP seal. Test harness respects CSP without enabling unsafe-eval.
- Source and browser tests executed; native Windows and dependency audit still pending. No new model or motion changes.

## 0.9.0
Performance, security and integration; see docs/V0.9.0-PREVIOUS-README.md.

Earlier milestones are archived under docs/.
