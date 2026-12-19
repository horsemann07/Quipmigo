# Developer guide

## Prerequisites and dependencies

Use Windows 10/11, Python 3.12 x64 and the `py` launcher.
Runtime uses PySide6 6.8.3 and Python's built-in SQLite.
Internet is needed to install dependencies, not for intended normal runtime.

Keep all three dependency files. Their inclusion chain avoids duplication:

| File | Role | Contents |
|---|---|---|
| `requirements.txt` | Runtime | PySide6 pinned |
| `requirements-build.txt` | Build / CI | Includes runtime; PyInstaller pinned |
| `requirements-dev.txt` | Optional developer tooling | Includes build; Playwright and Pillow |

Setup already installs the build requirements. Install developer dependencies
only when developing browser smoke tests or asset utilities:

```powershell
.\scripts\setup.cmd
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

Playwright browser installation is a separate optional step. No package
versions changed as part of the documentation reorganization.

## Repository layout

```text
Quipmigo/
├── .github/                 # Existing GitHub Actions workflows
├── assets/                  # Renderer, models, dialogue, icons and artwork
├── desktop/                 # Windows/Qt runtime
├── docs/                    # Current guides, media and historical archive
├── godot/                   # Earlier prototype project
├── playground/              # Offline animation/comedy labs
├── scripts/                 # Setup, build, run, installer, diagnostics and tests
├── packaging/               # Tracked Inno Setup installer definition
├── src/                     # Character behavior
├── tasks/                   # Storage, scheduling, deadlines, hydration
├── tests/                   # Automated regression suite
├── tools/                   # Build/generation/smoke utilities
├── main.py
├── README.md
├── CHANGELOG.md
├── SECURITY.md
├── LICENSE                  # Keep your existing license
├── requirements.txt
├── requirements-build.txt
├── requirements-dev.txt
├── .gitattributes
└── .gitignore
```

`.venv/`, `output/` and `packaging/` (generated spec) are local build products (only generated .spec files inside packaging/). Keep the tracked packaging/Quipmigo.iss installer definition. Retain .git, .github and LICENSE
when updating a checkout. A duplicate nested `Quipmigo/` from ZIP extraction
should not be committed; compare it against the root before removing it.

## Commands

| Command from root (PowerShell) | Purpose |
|---|---|
| `.\scripts\setup.cmd` | Install dependencies; check renderer integrity |
| `.\scripts\test.cmd` | Run Python unit/regression suite |
| `.\scripts\diagnostics.cmd` | Report runtime and DB health |
| `.\scripts\run.cmd --show` | Open dashboard |
| `.\scripts\run.cmd` | Background/tray launch |
| `.\scripts\run.cmd --demo` | Preview one water reminder |
| `.\scripts\run.cmd --safe --show` | Startup without optional native hooks/hover |
| `.\scripts\run.cmd --cpu --show` | CPU renderer fallback |
| `.\scripts\build.cmd` | Build PyInstaller portable directory |
| .\scripts\installer.cmd | Build portable directory and compile installer (Inno Setup 6.3+) |

The CMD scripts avoid
PowerShell script execution-policy issues.

## Windows build

Exit Quipmigo and close any locked DLLs/executable. Run:

```powershell
.\scripts\build.cmd
.\output\portable\Quipmigo\Quipmigo.exe --show
```

Output contains `Quipmigo.exe` and `_internal/` beneath
`output/portable/Quipmigo/`. Keep that folder intact. PyInstaller uses absolute
asset paths, explicit data inclusions, the approved Quipmigo icon and Windows version metadata derived from desktop/core.py. The local
generated spec is kept under packaging; do not commit generated specs or EXEs.

## Windows installer

Install Inno Setup 6.3 or later from its official website and run
scripts\installer.cmd. The script finds ISCC.exe, builds the portable
package and compiles packaging/Quipmigo.iss with the current app version.
The setup EXE is in output/installer/. See [Installation](INSTALLATION.md)
for upgrade policy.

## Renderer and asset maintenance

`assets/desktop_overlay.html` is the sealed current runtime. The manifest
`assets/runtime-integrity.json` records the exact byte length and SHA-256.
Keep the bundled HTML LF line endings using .gitattributes.
Check integrity before every build; after an intentional trusted renderer
edit, review changes and regenerate the manifest with
`python tools/seal_runtime.py`. Do not re-seal unexplained modifications.
The legacy asset builders may overwrite runtime fixes; do not regenerate the
production HTML from old prototypes without integrating and verifying those
fixes first.

Open `playground/Comedy-Lab.html` and
`playground/Spider-Man-Cinematic.html` locally for offline development.
Browser smoke tools from older prototypes may generate screenshots under
docs; treat them as scratch output and relocate relevant evidence to a
versioned media folder rather than committing duplicates.

## Git and CI/CD

The workflow builds and tests Windows source, packages the installer and
portable ZIP, and runs a disposable-runner install/reinstall/uninstall
smoke test. Uploads include SHA-256 hashes. Ordinary branch pushes,
pull requests and manually triggered runs produce build artifacts only.
A push of a version tag matching the current runtime version creates a
draft GitHub release, without replacing an existing release.

The existing v2.0.0 tag is not changed by the source update. Run the workflow
manually on the updated branch to obtain Windows build artifacts. For later
releases update VERSION in desktop/core.py and release documentation,
test, then create the intended new version tag. Keep the installer AppId
and per-user install mode unchanged.

Do not commit .git backups, generated specs, output binaries, database,
settings, credentials or private logs. See [Testing](TESTING.md).
