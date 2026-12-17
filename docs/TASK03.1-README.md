# DexMate V0.6.0 — Task Database and Task Management

**Cumulative source release:** Task 01 Spider-Man + Task 02 desktop integration + Task 03.1 local tasks and manual daily planning. T-shaped development: finish one complete Spider-Man desktop companion before adding Po. The approved V0.3.1 animation runtime is unchanged. No external models or extra reminders have been added.

## Start on Windows

Extract into a separate folder. Open PowerShell in the `DexMate` directory that contains `main.py`. Exit the old DexMate instance first. The application uses the same per-user data directory as V0.5.0, so settings are retained. If you have real task data from a later build, back it up before running an older build.

```powershell
.\scripts\setup.cmd
.\scripts\test.cmd
.\scripts\run.cmd --show
```

Python 3.12 with the Windows `py` launcher is required for setup. Setup installs the existing pinned dependencies. Runtime is offline. The `.cmd` wrappers avoid unsigned PowerShell script errors; no execution-policy change or administrator access is required.

## Task dashboard

Open **Tasks** in the left navigation. Click **+ New task** and enter:

| Field | Rule |
|---|---|
| Task description | Required, 1–500 characters |
| Due date | Optional; date picker |
| Priority | High / Medium / Low (default Medium) |
| Status | To do / In progress / Completed (default To do) |

Select Save to persist immediately. The task table sorts High before Medium before Low, then earliest due date, no due date last within its priority, and ID for stable ties. Overdue tasks have a `!` marker. Search is literal substring matching (SQLite `lower`, ASCII case-insensitive); filter by priority, status, archived and today's plan. Select a row to edit, mark completed or reopen. Archive is a reversible soft-delete; archived tasks are not included in active statistics or new daily suggestions. Restore from the archived filter. Task descriptions are plain text, not executable markup.

The Overview displays pending, completed and overdue counts. Counts are across active tasks, not lifetime totals. The dashboard starts with an empty task database; no sample tasks are inserted into the actual data.

## Quick task entry

Press **Ctrl+Shift+T** while DexMate is running, or use **Quick add task** from the tray menu or dashboard. The compact native dialog opens independently when the dashboard is hidden. Save writes directly to the same task table. Cancel writes nothing. The single Windows `RegisterHotKey` registration uses MOD_NOREPEAT and does not install a keyboard hook or record typing. Ctrl+Shift by itself is a modifier-only chord and cannot be registered using the chosen API; T is the proposed extra key. This shortcut can override a browser's reopen-tab shortcut while enabled. Disable it in Settings if desired; if registration fails, use the tray or dashboard. Native global hotkey delivery requires Windows testing.

## Manual daily priorities

Click **Choose today's top 3 / 5**, or use the tray menu **Today's priorities**. Choose Top 3 or Top 5, search, check tasks, or click Suggest priorities. Suggestions use active unfinished tasks in priority/due-date order. Existing selections are restored on reopening; select Save to confirm. You can choose fewer than the limit or explicitly save an empty plan. Reducing the limit trims selections to the first available items. A new plan starts with suggested tasks selected, but nothing is persisted until Save. Saving replaces that date's plan atomically, rather than creating duplicates. The table's Today column shows saved rank; the Today-only filter shows selected active tasks, including completed ones. Archive hides a task from the default table but preserves its plan membership; enable archived view to see it. A later edit to task priority does not change the stored rank until you save the plan again.

Daily plans are keyed by local calendar date. Unfinished tasks automatically remain in the pending pool tomorrow without copies. Completed and archived tasks are excluded from new suggestions. Previous plan memberships are retained; task status/description are live references, **not immutable historical snapshots**. A manual plan is date-bound when the dialog opens. Automatic day-boundary refresh, first-session morning prompts, timed water reminders, real snooze and evening/shutdown review are V0.7.0 scope, not implemented here. Reopening the dashboard refreshes today's date and data.

## Background operation and animation

All V0.5.0 features remain: 13 Spider-Man entrance skills, transparent overlay, separate interactive popup, silent tray startup, double-click to open, close to tray, DND, optional Windows startup, dark/light theme, humour settings, monitor selection. **All character reminder buttons still play previews only.** They do not schedule reminders or modify task records.

```powershell
.\scripts\run.cmd
.\scripts\run.cmd --demo
.\scripts\run.cmd --cpu --show
```

Exit the active instance before launching another command. Native Windows transparent rendering and system tray still need acceptance on your laptop. See `docs/TASK02-README.md` for previous integration details.

## SQLite database and security

- `%LOCALAPPDATA%\DexMate\tasks.sqlite3` — automatically created, schema version 1. `tasks`, `daily_plans`, `daily_plan_items` tables; foreign keys, constraints, parameterized SQL and atomic writes. No new third-party dependency for storage.
- Settings and rotating logs remain in `%LOCALAPPDATA%\DexMate`. Task records are not intentionally logged or transmitted. There is no cloud sync, account or external API. SQLite is local and **not encrypted**; Windows account and disk protection govern file access.
- Each database operation uses a short-lived connection. No background database poll, server or Windows service. No automatic reminder scheduler in this release.
- Back up or move data: exit DexMate first and copy `tasks.sqlite3` to a safe location. To restore, exit DexMate, preserve the current file as a backup, then copy the saved file into the same folder. Never share a real task database in troubleshooting unless you intend to disclose its contents.
- Schema version is checked on open; an unknown future schema is refused rather than overwritten. Database errors are not silently reset. No hard-delete button in this release.

## Build Windows EXE

```powershell
.\scripts\build.cmd
.\output\portable\DexMate\DexMate.exe --show
```

Copy the entire `output\portable\DexMate` directory including `_internal`, not only the EXE. Build is not pre-executed here; the source package contains the existing Windows build scripts. Task records live outside the portable folder.

## Verification

- 43/43 standard-library unit tests passed: 27 inherited character/desktop tests + 16 new task-store tests.
- New tests cover create/read/edit, completion/reopen, archive/restore, sorting, search, validation, statistics, persistent plans, atomic replacement, limit enforcement, carry-forward, empty plans and future-schema refusal.
- Python compile and `python main.py --check` passed. The 13-skill renderer is byte-identical to V0.5.0. Inherited browser test results are historical, not rerun for this release.
- PySide6 is unavailable in the verification container. Qt dashboard, global hotkey, native Windows transparency, GPU/CPU/RAM, and Windows EXE build are **not verified**. `tools/task_ui_smoke.py` is supplied for optional local verification with a temporary database:

```powershell
.\.venv\Scripts\python.exe tools\task_ui_smoke.py
```

See `docs/TASKS-UNIT-RESULTS.txt` and `docs/TASK03.1-ACCEPTANCE.md`. Do not mark Task 03.1 as Windows-accepted until the laptop checklist is completed.

## Roadmap

| Version | Scope | Status |
|---|---|---|
| V0.3.1 | Spider-Man model, 13 skills and edge-crawl | Approved prototype direction |
| V0.5.0 | Desktop overlay, tray and dashboard | Source implemented; Windows acceptance pending |
| V0.6.0 | Task database, task dashboard, quick entry, manual daily plan | Source implemented; 43 tests passed; Windows acceptance pending |
| V0.7.0 | First-session morning plan, 30-minute water reminder, 7 PM review, shutdown/restart recovery | Next |
| V0.8.0 | Animation, expression and humour refinement | Deferred |
| V0.9.0 | Integrated security, performance and Windows verification | Pending |
| V1.0.0 | Complete Spider-Man desktop companion | Target |
| V1.1.0 | Po character | Deferred |

No lunch reminder, extra characters, or OneNote sync yet.
