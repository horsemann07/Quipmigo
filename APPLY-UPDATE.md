# Applying this full Quipmigo V2.0.0 source update

This archive is a clean, complete source tree based on the supplied
DexMate (2)(1) ZIP. It excludes the original .git directory and history,
generated output, .venv, cached Python files, and generated PyInstaller specs.
It includes the original feature code and approved branding, plus installer
source, CI/CD and refreshed documentation.

1. Disable sign-in startup in the old app, then exit the old and new app.
2. Back up your existing Git working tree and local task data. Commit or stash
   unrelated work. Extract this ZIP into the **existing Git repository root**,
   replacing the source files; keep its existing .git directory.
3. Remove only these obsolete active brand files if still present after
   overlaying, since their replacements/archived original are included:

   ~~~powershell
   Remove-Item -LiteralPath ".\assets\branding\dexmate.ico" -ErrorAction SilentlyContinue
   Remove-Item -LiteralPath ".\docs\images\dexmate-logo.png" -ErrorAction SilentlyContinue
   ~~~

   Historical originals under docs/archive are intentionally retained.
4. Run setup, regression tests and local app. Install Inno Setup on the build
   machine and run scripts/installer.cmd to produce the distributable Setup EXE.
5. Review the Git diff before committing. The archive does not edit your
   Git remote, existing v2.0.0 tag or release. Rename the GitHub repository
   and update origin separately when ready.

The existing v2.0.0 tag predates this source update. An ordinary push/manual
workflow run can build artifacts without moving that tag.
