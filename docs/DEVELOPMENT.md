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
DexMate/
├── .github/                 # Existing GitHub Actions workflows
├── assets/                  # Renderer, models, dialogue, icons and artwork
├── desktop/                 # Windows/Qt runtime
├── docs/                    # Current guides, media and historical archive
├── godot/                   # Earlier prototype project
├── playground/              # Offline animation/comedy labs
├── scripts/                 # Setup, build, run, diagnostics and tests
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

`.venv/`, `output/` and `packaging/` (generated spec) are local build
products. They are not architecture layers. Retain .git, .github and LICENSE
when updating a checkout. A duplicate nested `DexMate/` from ZIP extraction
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

The CMD scripts avoid
PowerShell script execution-policy issues.

## Windows build

Exit DexMate and close any locked DLLs/executable. Run:

```powershell
.\scripts\build.cmd
.\output\portable\DexMate\DexMate.exe --show
```

Output contains `DexMate.exe` and `_internal/` beneath
`output/portable/DexMate/`. Keep that folder intact. PyInstaller uses absolute
asset paths, explicit data inclusions and the existing Windows icon. The local
generated spec is kept under packaging; do not commit generated specs or EXEs.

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

Keep the existing .github workflows unchanged; their exact content was not
part of the documentation upload. Use an ordinary branch and review staged
changes. Do not commit the local DB, logs, virtual environment, credentials,
personal backups or generated binaries.

```powershell
git status
git add -A
git diff --cached --stat
git commit -m "docs: organize DexMate guides and archive historical releases"
git push
```

Expected release approach: run CI on ordinary branch/PR changes; publish a
GitHub release only on intended version tag pushes if your existing workflows
implement that condition. Keep existing tag V1.0.9 and do not create a new
tag for docs-only cleanup. V2.0 will have its own release notes and acceptance
decision. No CI/CD workflow or runtime code has been changed in this package.

See [Testing](TESTING.md) for checks and [Troubleshooting](TROUBLESHOOTING.md) for
integrity or startup failures.
