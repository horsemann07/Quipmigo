# Task 02 — Windows acceptance gate

Implemented source is not a passed Windows test. Run on the target laptop and check each box only after observing the behaviour. If any blocking issue arises, use the tray Stop/Exit command and report the `dexmate.log` from `%LOCALAPPDATA%\DexMate` and the relevant command output. Do not send private desktop screenshots unless desired.

## 02.1 — Native Windows host
- [ ] Setup installs PySide6 and PyInstaller successfully using Python 3.12.
- [ ] `scripts\test.cmd` reports 27 passing tests.
- [ ] `scripts\run.cmd --show` opens the native Qt dashboard without opening an external browser.
- [ ] Test left/right swing and upside-down descent; renderer backend visible in dashboard.
- [ ] Test `--cpu` fallback after exiting the previous instance.
- [ ] Play all 13 skills and check for rendering errors and smooth transitions.

## 02.2 — Transparent overlay
- [ ] Character is displayed directly above a normal application; no black or opaque rectangle.
- [ ] Click/select/type in the underlying application while the animation passes above it; keyboard focus does not change.
- [ ] Left crawl follows selected monitor left edge, then jumps inward and lands.
- [ ] Right crawl follows selected monitor right edge, then jumps inward and lands.
- [ ] Only reminder bubble is interactive; Done/Snooze/Dismiss trigger reaction and exit.
- [ ] After exit, overlay and popup are both hidden.
- [ ] Check secondary display and scaling at 100%/125%/150%, if available.
- [ ] Change display geometry during a performance; should stop cleanly.

## 02.3/02.4 — Background and tray
- [ ] `scripts\run.cmd` starts without visible dashboard and without a taskbar button.
- [ ] DexMate tray icon appears; expand Windows overflow arrow if needed.
- [ ] Double-click opens dashboard; close returns to tray.
- [ ] A second launch does not start a second companion.
- [ ] Right-click opens menu; Test water reminder and Surprise me work.
- [ ] DND stops an active preview and prevents a new one; disabling restores previews.
- [ ] Full-screen suppression works for target applications when enabled.
- [ ] Optional: explicitly enable startup and verify next sign-in, then disable if not wanted.
- [ ] Exit terminates companion and associated Qt WebEngine helper processes.

## 02.5/02.6 — Dashboard and settings
- [ ] Dark/light UI is readable at target DPI.
- [ ] Every listed skill can be selected and random mode varies entrances.
- [ ] English/Hinglish and humour selection work.
- [ ] Morning, water and evening previews show correct headings; no actual task scheduling yet.
- [ ] Unanswered preview auto-dismisses at configured timeout.
- [ ] Settings survive a restart; dialogue history persists if local storage is available.
- [ ] Monitor selector is correct and popup stays inside selected work area.

## Performance and release
- [ ] Check Task Manager idle CPU/GPU before and after first performance; capture peak/idle RAM. No numeric threshold has been approved yet.
- [ ] Check full-screen, low battery and sleep/resume behaviour on the actual laptop.
- [ ] Build with `scripts\build.cmd`; run `output\portable\DexMate\DexMate.exe --show` after exiting source instance.
- [ ] Verify portable folder on another Windows machine, if available.

Task 03 is not part of this package. All reminder buttons are previews. Task 01 final art, expressions, humour approval and Windows performance remain release gates.
