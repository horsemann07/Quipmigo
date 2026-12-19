# Testing and release verification

## Current result — Quipmigo V2.0.0

| Verification | Result | Scope |
|---|---|---|
| Source regression suite | 174/174 passed | Python / PySide6 6.8.3 in Linux |
| Task UI & cream theme smoke | Passed | Offscreen Qt, 940×650, 1120×730, 1700×900 |
| Schedule and settings smoke | Passed | Trigger order, retired evening options, persistence, session thresholds with simulated events |
| Renderer manifest | Passed after branding reseal | Bundled HTML size/hash checked |
| Other V1.0.6–V1.0.9 UI smokes | Four Qt UI smoke scripts passed | Updated branding, compact filters, schedule, review, startup dispatch; simulated Windows events |
| Installer/migration source contracts | Passed | Local SQLite backup, retained data, fixed installer identity, version resource |
| Installer compiler and actual installation/reinstallation/uninstall | Pending | Windows CI smoke recipe supplied; no Windows compiler in this environment |
| Native Windows, tray, DPI, lock/power event delivery | Pending full local acceptance | Physical Windows desktop |
| Full current renderer browser animation and FPS | Not certified | Dedicated browser/native performance test |
| Dependency vulnerability audit and distribution rights | Pending | Independent release gate |

The supplied historical test reports are retained in the [archive](archive/README.md).
They describe different source revisions and their counts must not be combined.
The current regression and four Qt offscreen UI smoke scripts were rerun on the rebranded source. Synthetic tasks only.

## Run verification

```powershell
.\scripts\setup.cmd
.\scripts\test.cmd
.\scripts\diagnostics.cmd
.\scripts\run.cmd --show
```

For optional Qt UI smoke tests, use the local Python from your environment:

```powershell
.\.venv\Scripts\python.exe tools\v109_task_polish_smoke.py
.\.venv\Scripts\python.exe tools\v108_ui_smoke.py
.\.venv\Scripts\python.exe tools\v109_ui_smoke.py
.\.venv\Scripts\python.exe tools\v108_native_hotfix_smoke.py
.\.venv\Scripts\python.exe tools\v107_ui_smoke.py
.\.venv\Scripts\python.exe tools\v106_ui_smoke.py
```

These scripts exercise actual Qt widgets, with native Windows calls mocked as
needed. On Linux set `QT_QPA_PLATFORM=offscreen`. Do not interpret offscreen
success as native Windows acceptance. Browser tests require optional dev
dependencies and installed browser binaries.

## Windows acceptance checklist

Test using synthetic projects/task data or a backup.

| Area | Required check | Status |
|---|---|---|
| Launch | Normal start and safe-mode diagnostic if needed; one instance; close/reopen | [ ] |
| Tray | Hover status, compact right-click menu, double-click dashboard, exit | [ ] |
| Tasks | Projects, move task, search, advanced filters, calendar today, selection highlight, complete/archive/restore | [ ] |
| Layout | Overview, settings, dark and cream themes; narrow/normal/full window, DPI and monitors | [ ] |
| Morning | All four trigger choices in correct order; time thresholds; save/skip once per date; due alerts | [ ] |
| Evening | Exactly time/lock/sign-out/shutdown options; no new entry-event trigger; configured threshold | [ ] |
| Review & lock | Save, snooze, defer, cancel; lock only after explicit choice; no auto-dismiss | [ ] |
| OS events | Win+L locks normally; queued review recovers after unlock; sleep/resume and sign-out/shutdown accepted where delivered | [ ] |
| Hydration | Done logs once, manual log/undo, no log on preview/snooze/dismiss; date rollover | [ ] |
| Movement | Interval, inactivity pause/reset and repeated reminders | [ ] |
| Comedy | No excessive repetition, chosen language/category, native fallback | [ ] |
| Character | Entrances, dialogue, exit, click-through, stop, no lingering renderer | [ ] |
| Security | Local integrity check, privacy-safe diagnostics, dependency audit, no unsafe sandbox flags | [ ] |
| Packaging | Build portable Windows executable and installer; test fresh install, in-place reinstall, real version upgrade, uninstall and retained data | [ ] |

## Release gate

Record the exact revision, Windows/Python version, test result and measured
performance. Document failures rather than marking unchecked items as passed.
Before public distribution, resolve third-party rights, dependency review
and native Windows acceptance. Create a release tag only after approval.
