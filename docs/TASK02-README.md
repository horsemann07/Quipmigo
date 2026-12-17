# DexMate V0.5.0 — Task 02 Desktop Integration

**Goal:** one complete Spider-Man desktop companion before adding Po or other characters (T-shaped development). This is a cumulative source package built from the approved Task 01 V0.3.1 edge-crawl lab. It includes the original generated 3D model, physics, 13 entrance sequences and character dialogue assets unchanged, plus a new Windows desktop host. No external character models were downloaded. Artistic polishing is deferred.

## Quick start (Windows 10/11 x64, Python 3.12)

1. Extract the ZIP into a new folder, e.g. `C:\Users\ragha\workspace\personal\DexMate-v0.5.0`. Do not overwrite the older DexMate until tested.
2. Open PowerShell or Command Prompt in the extracted `DexMate` directory containing `main.py`.
3. Run the commands below. The `.cmd` wrappers avoid the unsigned PowerShell script error experienced earlier. No execution policy change or administrator privilege is required.

```powershell
.\scripts\setup.cmd
.\scripts\test.cmd
.\scripts\run.cmd --show
```

Setup downloads pinned Python packages (PySide6 6.8.3, PyInstaller 6.12.0) from the configured pip package source. Runtime needs no Internet. The setup command requires Python 3.12 with the `py` launcher. The source tests use only the standard library; Qt runtime is separate.

In the dashboard select **Character & skills → Left-edge crawl**, then **Overview → Water reminder**, and minimize/hide the dashboard if desired. The character should climb the left edge of the selected screen work area, jump inward, land, and display a small independent reminder panel. Click Done, Snooze or Dismiss; these are previews only and do not change task data or schedule anything. The character should then exit and the overlay disappear. Test both sides, web swings and upside-down descent.

For silent background launch (close or exit the already running instance first):

```powershell
.\scripts\run.cmd
```

Use the Windows tray overflow arrow (`^`) if Windows hides the DexMate icon. Windows controls whether the icon is pinned or in overflow. Double-click the icon to open the dashboard; closing the dashboard hides it rather than quitting. Use the tray context menu to test a reminder, stop an animation, toggle DND or exit. If the platform does not provide a system tray the dashboard opens instead.

To start directly with a single preview, or explicitly use the CPU 3D fallback:

```powershell
.\scripts\run.cmd --demo
.\scripts\run.cmd --cpu --show
```

Exit DexMate between these commands; a single-instance lock prevents duplicate background processes. If the window is opaque or black even in CPU mode, stop the preview via the tray and report the issue. Native Qt compositor transparency is not yet verified.

### Build portable Windows EXE

```powershell
.\scripts\build.cmd
.\output\portable\DexMate\DexMate.exe --show
```

The build script invokes PyInstaller on the Windows machine. It packages the self-contained local HTML runtime and Qt WebEngine resources with the Python host. Copy the **entire** `output\portable\DexMate` folder, including `_internal`, to run elsewhere. The EXE is not included in this source ZIP and the Windows build has not been executed here. `.ps1` wrappers are included for environments permitting scripts; `.cmd` is the recommended path.

## Task 02 implementation

| ID | Feature | Status |
|---|---|---|
| 02.1 | Native Windows desktop host + WebGL2 / CPU 3D rendering | Source implemented; browser renderer tested; Windows host unverified |
| 02.2 | Transparent, click-through desktop layer + separate response panel | Transparent browser alpha tested; native compositor/input unverified |
| 02.3 | Background operation, single-instance lock, optional startup | Source implemented; Windows verification pending |
| 02.4 | Windows system tray, double-click, close-to-tray, exit | Source implemented; Windows verification pending |
| 02.5 | Desktop dashboard, dark/light themes, skill controls and diagnostics | Source implemented; visual Windows acceptance pending |
| 02.6 | Shuffle, language/humour filters, monitor choice, DND, fullscreen gate, timeout | Source implemented; settings tests and renderer smoke tests passed; Windows gates pending |

### Architecture decision

Reuse the tested browser-based 3D renderer inside a native PySide6/Qt WebEngine desktop application, not an external browser window. This is **not a standalone Godot or Direct3D engine**. It preserves the approved 13 motion definitions, skinning and web physics, rather than porting or reimplementing them. The original Godot inspector and older labs remain included for reference only.

```
main.py / single instance / rotating local log
  -> desktop.host.Host (Qt application, tray, dashboard, lifecycle)
    -> desktop.core.Settings + desktop.windows foreground geometry gate
    -> Overlay (Qt topmost, frameless, no focus, click-through)
       -> local Qt WebEngine view (transparent page)
          -> assets/desktop_overlay.html (approved 3D animation + bridge)
    -> ReminderPopup (only interactive area; native Qt buttons)
```

The renderer starts lazily on the first preview. When a performance ends the RAF loop stops, the overlay hides and polling stops. The WebEngine process remains loaded to preserve fast subsequent appearances and session shuffle state; its idle memory is not zero. CPU fallback paints at up to approximately 24 FPS; WebGL path caps drawing near 60 FPS. Actual GPU/CPU/RAM numbers require measurement on Windows. The host polls snapshots only while a performance is active, at 150 ms. The Qt main process is a normal user-session application, not an installed Windows service.

### Features and decisions

- Single character: Spider-Man. Po is deferred until V1.0 works end-to-end.
- All 13 skills selectable; default shuffle prevents immediately repeated entrance when possible. Compatible randomized exits, dialogue filtering and reactions are inherited from Task 01. The JavaScript dialogue history uses local storage when supported; persistence in the Windows host is unverified.
- The chosen monitor uses its available work area (taskbar excluded). Default is monitor under cursor; primary or named display can be selected. Active performance stops if its display geometry changes. Wall-crawl edges correspond to this area; exact Windows DPI and ultrawide behaviour require testing. Some non-wall entrance paths inherit the original fixed stage positions.
- Separate response panel positioned near the character, clamped to selected monitor. Done/Snooze/Dismiss are animation reactions only. No automatic reminder scheduling, task persistence or actual snooze timers yet. After 45 seconds unanswered by default, the preview dismisses automatically; configurable 15–180 seconds.
- DND immediately stops and blocks performances. Full-screen suppression uses foreground window geometry only on Windows; this is a heuristic, not a guaranteed game/presentation detector.
- Optional Windows startup checkbox (off on a clean install). Only if explicitly enabled, a current-user `Run` registry value named `DexMate` is written. Disable it before moving/deleting the project or portable EXE. No administrator privilege or service installation.
- Local settings and logs in `%LOCALAPPDATA%\DexMate`. A per-user named Qt WebEngine profile stores local dialogue history/cache. Only the packaged local HTML file may be requested; remote network navigation, popups, clipboard access and plugins are disabled. No screenshot capture, keylogging, external telemetry or cloud account. Logs contain lifecycle status and renderer errors, not task data. Dependencies are third-party software, not independently security-audited; future distribution needs licence review including the character likeness.

## Verification performed

- 27/27 standard-library Python tests (19 inherited Task 01 + 8 new settings/placement/bridge tests).
- All 13 animation trajectories sampled in Chromium with the desktop adapter.
- Four complete CPU-rendered browser performances: left wall/water/Done; right wall/morning/Snooze; upside-down/evening/Dismiss; web swing/entertainment/Done. All returned to ready state, rejected concurrent starts and had no JS errors.
- Transparent idle pixels verified (alpha=0), active alpha channel verified (background transparent, character opaque), animation frame loop stops when idle. Explicit stop tested.
- Python syntax compilation and source `--check` passed.
- Qt/PySide6 not installed in the verification container; actual Qt app, Windows tray, OS window composition, click-through, startup registry and PyInstaller build not executed. Browser CPU rendering is not evidence of Windows GPU performance.

Logs: `docs/DESKTOP-UNIT-RESULTS.txt`, `docs/DESKTOP-BROWSER-RESULTS.txt`. Actual transparent browser frame: `docs/desktop-transparent-frame.png`.

## Development roadmap

- V0.3.1: Task 01 model/skills/edge-crawl prototype — preserved, initial direction approved. Final animation polish, expressions/reactions and comedy quality deferred.
- V0.5.0: Task 02 desktop integration — delivered as source; complete Windows acceptance checklist before sign-off.
- V0.6.0/V0.7.0: Task 03: SQLite tasks, quick task shortcut, first-session morning plan with top 3 or 5, configurable 30-minute water reminder, 7 PM evening review with shutdown/restart recovery. No lunch reminder for now.
- V0.8–V1.0: integrated animation/dialogue polish, tests, security/performance, packaged release with Spider-Man.
- V1.1: Po, after full single-character application works.

## Files

- `desktop/`: host, settings, Windows integration and positioning logic.
- `main.py`: application entry point.
- `assets/desktop_overlay.html`: generated desktop renderer. Rebuild from the preserved approved playground with `python tools/build_desktop_overlay.py`.
- `playground/Spider-Man-Cinematic.html`: approved original standalone lab, unchanged.
- `assets/`, `src/`, `tools/`, `godot/`, `tests/`: retained Task 01 sources and assets.
- `scripts/`: setup/run/test/build wrappers; `packaging/`: generated PyInstaller spec directory.
- `docs/TASK02-ACCEPTANCE.md`: Windows manual acceptance checklist.
- `docs/TASK01-README.md`: prior README; `docs/PRODUCT-BASELINE.md`: original plan, superseded by this T-shaped roadmap.
