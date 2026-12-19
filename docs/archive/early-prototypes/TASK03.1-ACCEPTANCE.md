# DexMate V0.6.0 — Task management acceptance

## Verified in this environment
- [x] 43 standard-library tests passed (16 new storage tests)
- [x] Create and persist tasks in SQLite; schema check
- [x] Edit, completion, reopen, archive and restore
- [x] Priority/due-date sorting, literal search and filters
- [x] Daily plan persistence, validation, 3/5 limit, replacement and carry-forward
- [x] Existing renderer unchanged; Python compile and --check passed

## Windows checks (not yet executed)
- [ ] Launch via `scripts\run.cmd --show`; dashboard opens on demand
- [ ] Tasks page initially empty on clean install
- [ ] Add a task with due date, High priority and To do status
- [ ] Add lower-priority tasks and confirm ordering
- [ ] Search, priority and status filters work; overdue marker shown
- [ ] Edit task, mark completed, reopen, archive, restore
- [ ] Close dashboard, press Ctrl+Shift+T; compact dialog opens, dashboard remains hidden
- [ ] Save from shortcut; task appears in dashboard after reopening
- [ ] Disable hotkey, verify tray entry still works
- [ ] Choose Top 3 or Top 5; suggestions are pending and priority sorted
- [ ] Select fewer tasks, cancel without changes, confirm plan and view Today-only filter
- [ ] Exit and restart; tasks and daily plan are restored without duplicates
- [ ] Change plan and confirm same-day record replaces prior selection
- [ ] Verify dark/light theme, dialog layout and DPI scaling
- [ ] Verify existing 13 Spider-Man skill previews, click-through overlay and tray
- [ ] Build portable EXE and repeat task workflow

## Next release (not included)
- [ ] First-session morning planning trigger and missed-plan recovery
- [ ] Configurable water reminder, default 30 minutes, actual snooze scheduling
- [ ] 7 PM evening review, best-effort shutdown handling and missed-review recovery

Note: Native Qt/Windows UI, system tray, hotkey and performance have not been executed in the verification environment. Manual plans and task storage are implemented. No automatic reminders are claimed.
