# Security and privacy

**Scope:** Quipmigo source and recorded verification through the V2.1.0 feature baseline. This is a description of intended controls and recorded verification, not a security certification.

- Local desktop utility. No network connection is needed at runtime. Installation of Python packages and optional audits may use the internet.
- Runtime renderer is the exact bundled HTML file, restricted by Qt request interception and hash-based CSP. No remote fetch, external scripts, plugins, popups, clipboard access or downloads are intended. The Qt controls require Windows testing; CSP negative tests passed in Chromium.
- SHA-256 integrity manifest detects accidental or isolated asset modification. It is NOT a digital signature, publisher authentication or protection against an attacker who changes the application and manifest together.
- Production launch removes inherited WebEngine sandbox-disabling, Chromium flags, alternate process-path and remote-debugging environment overrides. Chromium sandbox effectiveness requires native verification. Browser tests use `--no-sandbox` only in the isolated Linux test container, not in production scripts.
- No keyboard hooks, screenshots, camera, mic, window title or document-content collection. Windows idle duration and foreground-window geometry, session events and one registered shortcut are used. User-entered task data is stored locally; not encrypted. SQLite backups also contain private task data. Protect your Windows account and backups; consider device encryption.
- Task inputs use SQL parameters; foreign keys and trusted_schema=OFF are enabled. Settings files are size-limited and atomically replaced. The diagnostics command excludes task content, usernames, paths and logs; local log files may still contain technical paths or errors. Review before sharing.
- No administrator rights, Windows service, forced shutdown delay, automatic software updater, or code execution from downloaded dialogue assets is intended. Autostart is opt-in and uses HKCU Run.
- Dependencies are pinned to the previous tested source versions; they have NOT been checked against current vulnerability databases here. `pip check` validates installed dependency compatibility only. Run a current vulnerability scan (e.g. `pip-audit -r requirements-build.txt`) in a separate development environment, review Qt/Chromium security advisories and update/test before release. Do not consider this a penetration test, signed release or CVE-free build.
- Third-party character distribution rights have not been established. The experimental character models and scenes are not licensed official character assets. Review distribution rights before sharing character-inclusive builds. The MIT code license does not grant third-party character rights; see [third-party notices](THIRD-PARTY-NOTICES.md).

## Reporting a security concern

Use the maintainer’s private contact channel if available; do not post credentials, private task data, detailed exploit instructions or full diagnostic logs publicly. Include affected version, environment, reproduction steps with synthetic data and impact. No response SLA is promised for this personal project.

For data backup and local troubleshooting, see [User guide](docs/USER-GUIDE.md) and [Troubleshooting](docs/TROUBLESHOOTING.md).

## Installer and upgrade safety

The installer runs per-user without requesting elevation. Program files and user data use separate locations; uninstall does not delete the database or settings. The running-app mutex asks users to exit cleanly before an upgrade. The legacy migration creates a verified SQLite backup and does not overwrite existing data. This is a first-launch local migration, not cloud sync. Installer signing, Windows build acceptance and distribution rights remain pending.
