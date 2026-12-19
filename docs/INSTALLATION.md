# Windows installation and upgrades

Quipmigo 2.0.0 targets Windows 10/11 x64. The installer packages the Python,
Qt and local renderer runtime; end users do not need Git, Python, pip,
PyInstaller or Inno Setup.

## For users

1. Obtain the built Quipmigo-v2.0.0-Windows-x64-Setup.exe from a trusted,
   verified release and check its SHA-256 against SHA256.txt.
2. Exit any older Quipmigo or DexMate instance via its tray **Exit** action.
   If migrating from DexMate, disable its Windows sign-in launch first.
3. Open the installer. It installs for your account without administrator
   elevation, adds a Start menu entry and offers an optional desktop shortcut.
4. Launch Quipmigo. On first launch only, if the target data folder does not
   exist, previous DexMate data is imported locally. The old folder remains
   untouched. Re-enable Windows startup in Quipmigo settings if desired.

If you already copied data into the new folder, the app uses it and never
overwrites it with legacy data. The files are not automatically merged.
If both copies contain unique tasks, make backups before any manual migration.

## Updates

Download the newer trusted installer, exit Quipmigo and run the setup wizard.
The stable Inno Setup AppId and previous directory setting keep a single
installed application; no uninstall is required. The running-app mutex asks
users to close Quipmigo before setup or uninstall so that files are not being
used while they are replaced.

This is a **manual full-package, in-place upgrade**: it updates bundled
application files rather than deleting the user installation first. It is
not a binary-delta updater or an automatic background downloader.
Use an equal or newer supported version; downgrade/rollback is not guaranteed.
Make a backup before any update, particularly if database schemas change.

| Storage | Default location | Kept on upgrade and uninstall? |
|---|---|---|
| Application files | %LOCALAPPDATA%\Programs\Quipmigo | Replaced/removed by setup/uninstall |
| Task, project, water and review data | %LOCALAPPDATA%\Quipmigo\tasks.sqlite3 | Yes |
| User preferences | %LOCALAPPDATA%\Quipmigo\settings.json | Yes |
| Comedy rotation history | %LOCALAPPDATA%\Quipmigo\comedy-history.json | Yes |
| Legacy data (if present) | %LOCALAPPDATA%\DexMate | Yes |

Uninstall from Windows **Settings → Apps → Installed apps**. The installed
program and shortcuts are removed. The local data folder stays available
for reinstall. Uninstall removes only a Quipmigo startup entry that points
at the installed executable. No user task files are removed.

## For maintainers: build the installer

Windows x64, Python 3.12 x64, and [Inno Setup 6.3+](https://jrsoftware.org/isdl.php)
are required on the build machine only.

~~~powershell
.\scripts\setup.cmd
.\scripts\test.cmd
.\scripts\installer.cmd
~~~

The script builds the portable app first and compiles
packaging/Quipmigo.iss using desktop/core.py VERSION as the source of truth.
Output:

~~~text
output/portable/Quipmigo/Quipmigo.exe
output/installer/Quipmigo-v2.0.0-Windows-x64-Setup.exe
~~~

In GitHub Actions, select the Quipmigo CI-CD workflow and run it on the updated
branch. Download its **Quipmigo-Windows** artifact, containing the Setup EXE,
portable ZIP and SHA-256 checksums. Only new matching version-tag pushes
generate a draft release; existing tags/releases are not overwritten.
Future versions must retain the same AppId, architecture and per-user install
mode.

## Verification and release caution

This source includes a Windows CI test that installs the app into a disposable
runner folder, runs installed executable integrity checks, seeds synthetic
task data, reinstalls with the same version, confirms byte-identical data,
and uninstalls while preserving the records. It must run successfully on
Windows before distribution. A true later-version upgrade and interactive
tray, icon and reminder behavior require native acceptance too.

This installer is unsigned unless the maintainer adds trusted code signing.
Do not bypass Windows security warnings; obtain the verified installer from
the maintainer. Third-party character rights and dependency/security review
are still required before public redistribution.
