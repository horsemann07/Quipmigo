# Troubleshooting

These procedures consolidate applicable V1.0.1 runtime fixes and V1.0.8
Windows startup hotfix information. The current source already includes those
fixes; do not reapply their older patch files.

## Startup, performance and build

| Symptom | Action |
|---|---|
| Dashboard does not open | Exit any existing tray instance; run `scripts\run.cmd --show`. Check local log. |
| QAbstractNativeEventFilter pure virtual / TrayHover::tick slot exception | Verify source is Quipmigo V2.0.0 or later (includes concrete window event dispatch and slot hotfix). Run `scripts\run.cmd --safe --show` to isolate optional Windows integration. |
| No character dialogue / stuck animation | Stop performance from tray/dashboard; test another skill, then `--cpu --show` if GPU/WebGL issue. Current watchdog can show native fallback and release stuck renderer. CPU path may be slower. |
| Renderer integrity failed | Restore trusted renderer and its matching manifest. Verify .gitattributes preserves LF; do not bypass checksum or automatically re-seal corrupt assets. |
| Missing dependency / venv | Run `scripts\setup.cmd` using Python 3.12 x64. |
| Build missing assets | Run `scripts\build.cmd` from correct checkout; use bundled script with absolute paths. Do not reuse stale spec. |
| EXE/DLL locked | Exit Quipmigo completely; inspect `Get-Process Quipmigo -ErrorAction SilentlyContinue`; rebuild only after process exits. |
| Shortcut unavailable | Check General shortcut registration status and choose another combination; try Quick add from tray. |
| Tray not available | Dashboard mode is used when system tray is unavailable; check Windows taskbar and hidden icons. |

## Installer and upgrade issues

- If Setup says the app is running, right-click the Quipmigo tray icon and choose Exit. Do not merely hide the dashboard.
- If the first launch cannot import legacy data, close the old DexMate process and retry; do not delete either data folder. If both folders exist, back them up separately before any manual import.
- If Windows shows a publisher warning, this is an unsigned hobby-project build. Verify the release source and SHA-256; do not disable security features.
- See [Installation](INSTALLATION.md) for storage paths and reinstall procedures.

## Reminder and data issues

- Morning reminder only fires for a selected qualifying condition and no
  earlier than its configured threshold. When all conditions are unchecked,
  choose an option. A saved or skipped plan does not reappear that date.
- Evening login/unlock/resume were removed as trigger choices. An old pending
  end-of-session review may still be restored on the next active session.
- Windows normal sign-out/shutdown cannot reliably show a popup before the
  system terminates it. Review now is the manual pre-exit option; Review &
  lock is the controlled lock option.
- If repeated alerts are unexpected, inspect Overview status, chosen intervals,
  recent shown time and whether the relevant plan/review was saved/skipped.
- If water total appears wrong, confirm Amount per Done and use Undo for the
  latest incorrectly logged entry. Previews do not record servings.
- If reminders pause, check DND, fullscreen suppression, active-time counter,
  lock/inactivity state and individual reminder enable switches.
- An update of source code does not migrate personal data to another laptop.
  Do not delete the local data directory to resolve an ordinary UI issue.

## Collect diagnostic information

```powershell
.\scripts\diagnostics.cmd
.\scripts\run.cmd --safe --show
```

The diagnostics output reports package versions, platform, SQLite/runtime
integrity status and unsafe override presence without task descriptions,
usernames or log details. Inspect `%LOCALAPPDATA%\Quipmigo\quipmigo.log`
locally. Redact usernames, paths, credentials, task descriptions and other
private content before sharing any traceback or log.

Safe mode disables optional native shortcut, session-event and custom hover
integrations for the current launch only. It does not disable all runtime
security controls. Event-dependent reminders and shortcuts require normal
mode. Do not modify sandbox flags to fix ordinary startup issues.

## Historical reference

- [V1.0.1 runtime hotfix](archive/v1.0.0/RUNTIME-HOTFIX.md)
- [V1.0.4 daily reminder hotfix](archive/v1.0.4/V1.0.4-HOTFIX.md)
- [V1.0.8 startup hotfix](archive/v1.0.8/V1.0.8-WINDOWS-STARTUP-HOTFIX.md)
- [V1.0.9 consolidated release](archive/v1.0.9/V1.0.9-CONSOLIDATED.md)

These are archived for history. Follow the current procedures above rather
than installing them on top of V1.0.9.
