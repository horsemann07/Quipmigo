# Quipmigo V2.0.0 — Dashboard and optional task notes
Windows-only consolidated overlay for the latest V2.0.0 source. Includes the previous issue #1/#2/#3/#5 fixes and Windows startup compatibility correction. Do not apply it to the V2.1.0 macOS beta.
 
Exit Quipmigo, commit or stash local changes, and back up your Quipmigo data folder. Extract this archive directly into the existing repository root containing main.py. Overwrite the listed files. No new dependencies, renderer assets, installer, version, release tag, or workflow changes. The separate Notes page is intentionally a placeholder.
 
Sidebar order: Overview, Reminders, Tasks, Character, Notes, Settings; Diagnostics remains at the bottom. The Reminders page has Status, Break timers (including DND and fullscreen suppression) and Daily schedule. Overview and Reminders status use the same scheduler and hydration log. Review/lock actions live in Reminders; preview/stop in Character. General Settings retains theme, display and Windows integration.
 
Task Notes: optional checkbox, off for new tasks. Existing notes open enabled. Max 3,000 characters. Plain text, Markdown write/preview, searchable; unchecking and saving clears notes, cancel preserves notes. Linked resource loading and external navigation are disabled. The additive task_notes table is automatically created in the existing v3 DB, without changing the schema version; old clients can still open the file. Old review snapshots remain read-only; notes are attached to live tasks, not historical review snapshots.
 
Verify in PowerShell:
    .\scripts\test.cmd
    .\.venv\Scripts\python.exe tools\dashboard_notes_smoke.py
    .\scripts\run.cmd --show
 
Verification on Linux / Qt 6.8.3 offscreen: 181/181 unit tests; new dashboard notes smoke; previous issue fix smoke; v108/v109 UI layout and startup smoke; runtime integrity. Inspect real Windows launch, double-click, note formatting, reminders and theme switching before commit. No real macOS validation.
 
Preview images in patch-guide/previews are actual offscreen Qt captures with synthetic data, not native Windows screenshots. Do not copy patch-guide into your repository if you don't want test screenshots.
