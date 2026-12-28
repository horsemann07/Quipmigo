# macOS support — Quipmigo 2.1.0 Beta

This is a **developer/tester beta**, not a verified public macOS release.
Windows uses the existing Win32 services and installer identity. The app, tasks,
SQLite schema, comedy bank and local 3D renderer remain shared. No assets are
replaced by this patch.

## Compatibility and limitations

| Feature | Windows | macOS beta |
|---|---|---|
| Dashboard, projects, tasks, water history | Existing | Shared Qt/Python code |
| Automatic active-use break and deadline reminders | Win32 idle duration | Quartz elapsed-input duration |
| Morning / evening time triggers | Existing | Supported; new macOS installs default to 10:00/19:00 time triggers |
| Session notifications | Existing Win32 | Workspace session switches, sleep/wake, display sleep/wake, power-off: best effort |
| Evening review and persistent defer | Existing | Time-based review; next session/next app launch can rearm deferred reviews |
| Review & lock, sign-out/shutdown control | Existing | Not provided; never interfere with system lock or shutdown |
| Global quick-add shortcut | Existing | Deferred; menu bar/overview quick add and Command+Option+T when dashboard is focused |
| Automatic login registration | Existing | Manual System Settings login item |
| Full-screen interruption detection | Existing | Deferred; use Do not disturb |
| Tray hover countdown | Existing | Menu-bar menu contains status and actions |
| Transparent overlay | Existing | Shared Qt renderer; Retina, focus, multi-display, Spaces and GPU behavior need native acceptance |
| Installer/update | Inno Setup | Versioned .app in DMG / ZIP; install by replacing application bundle after quitting |

Session activation is **not** equivalent to all lock/unlock events. Apple
notifications may be omitted during actual shutdown or logout; Quipmigo cannot
guarantee pre-lock or pre-shutdown interaction. Keep the evening time trigger
enabled. No keystrokes, screen images or window titles are recorded. Missing idle
data pauses the scheduler, rather than assuming the user is active.

## Simulate macOS on Windows (before using a Mac)

After applying the consolidated patch, exit any normal app instance and run in
PowerShell from the repository root:

```powershell
.\scripts\setup.cmd
.\scripts\test.cmd
.\scripts\run.cmd --mock-macos --show
```

The dashboard opens on **macOS Simulator**. It uses macOS capability flags,
the real shared scheduler and synthetic macOS session notifications. It never
changes Windows platform detection or calls macOS native APIs. Real tasks,
settings, water records and joke history are not loaded. Test data is written
to a fresh temporary directory and normally removed on exit; an interrupted
process may leave a temporary folder. Native tray and login/lock registration
are disabled in simulation; the Windows Qt renderer is used for visual previews.

| Test | Procedure |
|---|---|
| Morning | Reminders → Daily schedule: select startup or unlock; set 10:00. In simulator set 09:00 then simulate startup/unlock; set 10:00 and evaluate. |
| Evening time | Select time trigger at 19:00, set simulated time to 19:00, evaluate. |
| Evening session | Select session inactive or power-off trigger only, set 19:00, simulate lock or power-off, then unlock or app start. The pending review should appear on the active session. |
| Water / walking | Disable daily reminders if needed; set interval and use Advance 5/30 min. Fast-forward stops once a reminder opens. |
| Idle | Select Away or Activity unavailable, evaluate and advance; active-use timers should pause. |
| Sleep / wake | Simulate sleep, advance time, wake; movement timer resets and sleep time does not count. |

Set the clock using a 24-hour time field. The simulated date remains today so
task dates stay consistent. Restart the simulator for a clean daily review state.
The simulator does not emulate macOS logout (not supported in this beta), menu-bar
placement, AppKit/Quartz delivery, Metal graphics, packaging or signing. These
still need a Mac. No actual computer lock, sleep or shutdown is performed.
To return to normal operation run `.\scripts\run.cmd --show` without the mock flag.

## Run from source

Use a Mac with Python 3.12 and Git. CI targets macOS 15, both Apple Silicon and
Intel. Earlier macOS versions are not claimed as supported until tested.

```bash
git clone https://github.com/horsemann07/Quipmigo.git
cd Quipmigo
PYTHON=python3.12 bash scripts/setup.sh
bash scripts/test.sh
bash scripts/run.sh --show
```

Use the menu-bar Q icon to open the dashboard, quick add, review and exit. If the
menu bar icon is unavailable, the dashboard opens automatically. The app may
also appear in the Dock. For troubles with optional native integrations use
`bash scripts/run.sh --safe --show`. To test CPU rendering use `--cpu`.

## Build a portable app (no Python needed on the target Mac)

On macOS, after setup:

```bash
bash scripts/build.sh
open output/macos/Quipmigo.app
```

Outputs:
- `output/macos/Quipmigo.app`
- `output/macos-release/Quipmigo-v2.1.0-macOS-arm64-Beta.zip` (Apple Silicon), or
  the corresponding `x86_64` archive (Intel).
- Matching `-Beta.dmg` disk image with an Applications shortcut.

The build uses PyInstaller 6.12 and verifies the app's renderer integrity,
diagnostics, ad-hoc signature, ZIP integrity and DMG verification. Do not use the Windows
executable on Mac. PyInstaller must run on macOS. The bundles are not Developer
ID signed/notarized; Gatekeeper may reject downloaded binaries. Do not disable
Gatekeeper or remove quarantine globally. A trusted, locally built app is the
recommended development route until signing/notarization is configured.

## Install and upgrade

For a trusted, verified archive matching the Mac architecture, quit Quipmigo,
unzip it, and copy Quipmigo.app into Applications (or your user Applications
folder). For an update, quit the running app and replace the existing app bundle
with the newer compatible bundle. No Python setup is required for a bundled app.

To enable login launch manually, open System Settings → General → Login Items
(or Login Items & Extensions), and add the installed Quipmigo.app. Remove it
there to disable automatic startup. Do not install a daemon or give elevated
permissions.

Local user data is outside the bundle:
- Windows: `%LOCALAPPDATA%\Quipmigo`
- macOS: `~/Library/Application Support/Quipmigo`
- Linux fallback (not supported as a functional desktop target): XDG data home
  or `~/.local/share/Quipmigo`

Replacing the app does not replace the data folder. Windows DexMate migration
and backup code remain intact. Cross-device data is not automatically synced;
use the existing `--backup` CLI and manually migrate only with the app closed.
Do not overwrite an existing destination database without a backup.

## Native acceptance checklist (not completed in the Linux environment)

1. CI must pass Windows regression tests, build and installer reinstall test.
2. CI must pass both macOS runner test/build checks. Download the matching DMG or ZIP.
3. Launch on actual Mac; open menu/dashboard; create, edit, complete and archive
   synthetic tasks/projects. Restart and verify persistence.
4. Set water/movement to short intervals; confirm reminders progress during
   activity, pause when idle, and do not catch up in a burst after sleep.
5. Test morning/evening time conditions, Done, Snooze and Next session.
6. Test actual lock/unlock, session switch, sleep/wake and shutdown; note absent
   notifications, never claim guaranteed pre-lock behavior.
7. Preview animations with GPU and CPU; check transparency, click-through, native
   focus, safe popup bounds, Retina, multiple displays and Spaces. Use DND in
   full-screen apps; suppression is not implemented on Mac.
8. Confirm archive checksums, install/update by bundle replacement, and retain
   all persisted data. Test a normal launch from Finder, not just Terminal.
9. Verify Apple Silicon and Intel on actual hardware before declaring parity.
10. Review dependencies, signing/notarization and third-party character rights
    before external distribution.

## Architecture

`desktop/platforms/base.py` defines capabilities and resource/data paths.
`platforms/__init__.py` selects the backend. Windows adapter delegates to
the existing windows/session/hotkey/tray/native-event modules. The macOS adapter
uses AppKit notifications and a Quartz elapsed-input API; it imports these only
when needed. Unsupported functions return a safe unavailable result. The Qt
host uses capability flags for controls. The shared scheduler and local data
model are unchanged.

PyInstaller stores macOS data in Contents/Resources. The resource resolver
selects that data directory so the existing local renderer integrity policy
does not need to be relaxed for the bundle.


## CI/CD integration

Pushes to master and pull requests build Windows and both macOS architectures.
Successful build artifacts and separate logs are retained for seven days.
A version tag must match desktop/core.py VERSION. The Windows job creates the
existing draft release independently of macOS success. If both macOS builds
succeed, their architecture-specific DMG/ZIP files and checksums are attached to
the same tag. A failed macOS build does not remove or block Windows assets.
The packages remain experimental, ad-hoc signed and not notarized.
