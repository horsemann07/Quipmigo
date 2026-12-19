# DexMate — Your Personal Desktop Assistant

**Status:** Redesign specification (v2.0 planning baseline, not implemented)

DexMate is an offline Windows 3D desktop companion that makes productivity reminders entertaining. The earlier sprite prototype is archived, not a release-quality implementation.

## Scope and development order

| Task | Deliverable | Priority |
|---|---|---|
| 01 | Five high-quality 3D characters, real animation, skills, expressions and comedy | P0 |
| 02 | Silent background application, system tray, transparent overlay and premium dashboard | P0 |
| 03 | Persistent tasks and exactly three reminder workflows | P1 |

Complete and approve one character performance before scaling to five. Do not add additional reminder categories until these workflows pass acceptance testing.

## Task 01 — Character experience

Proposed roster: Spider-Man (first benchmark: web swing, wall crawl, flips), Deadpool (savage comedy, moonwalk, dance), Iron Man (flight, landing, hologram effects), Goku (power-up, martial arts, teleport), Kakashi (ninja gestures, clones, smoke teleport, dry humour). Actual character models must be acquired or created with suitable rights; no licensed assets have been verified. Distribution requires appropriate permissions.

Use rigged GLB/glTF models with skeletal animation, facial expressions or morph targets where supported, natural foot contact, weight transfer, animation blending, body rotation and hand gestures. Common skills: walk, run, idle, talk, laugh, facepalm, sit, celebrate, disappointed reaction and character-specific entrance/exit. Moonwalk must have coordinated footwork, not a translated static image. Target 15–20 seconds for the initial demonstration, adjustable thereafter.

Performance sequence: select compatible character and entrance direction → enter → signature skill → show explicit reminder title and dialogue → idle while waiting → react to Done/Snooze → exit → suspend rendering. Entrances and exits vary by character, screen space and recent history. Never always enter from the right.

Dialogue styles: funny jokes, engineering jokes, sarcasm, roast, savage and Hinglish comedy. Support English/Hindi/Hinglish, configurable intensity, character-specific lines, shuffled pools and recent-history deduplication. Escalate humour on snooze only when enabled. Quality-review actual unique texts rather than counting template duplicates. No fabricated monitoring of browser tabs or user activity; any fake diagnostics must be clearly comedic. Voice is optional and not a release gate.

Example water line: “I have regenerative powers. You have a water bottle. Work with what you've got.” The heading must explicitly say Water reminder.

## Task 02 — Desktop application

- Launch silently as a per-user background process, not a privileged Windows service.
- System tray icon; double-click opens dashboard; closing dashboard hides it. No taskbar or Alt+Tab entry while hidden. Tray menu: open dashboard, quick add task, pause, DND, settings, exit.
- Configurable start with Windows; single instance; clean exit of all child processes.
- Transparent overlay, no unnecessary focus stealing, click-through except interactive controls, multi-monitor positioning and DPI scaling.
- Suppress overlays during fullscreen/DND by default; resume safely without a burst of queued reminders.
- Stop or suspend rendering while invisible; measure idle CPU/GPU/RAM and animation frame pacing on target Windows laptop.
- Dashboard: Home, Tasks, Characters, Reminders, Humour, Settings. Developer animation lab separate.
- Offline/local-first, no keylogging, screenshots, browsing surveillance or unnecessary network access.

## Task 03 — Exactly three reminder workflows

### 1. Morning task planning

Trigger on first available interactive session of the local calendar day, regardless of clock time. On first session, display all pending tasks, sorted by priority then due date (proposed tie-breaker). Select up to three or five, configurable; allow fewer if insufficient tasks. Save the daily plan and follow up using the selected tasks. On same-day restart restore the plan and show a concise priority recap; if no plan was confirmed, reopen selection. Never create duplicate daily plans. Persist completion changes immediately.

Task fields: ID, description, due date, priority (high/medium/low), status, created/updated timestamps, completion timestamp. Daily plan: local date, ordered selected task IDs, confirmation timestamp, review status. Pending tasks carry forward without duplication. Quick add and editing available in dashboard; shortcut can be added after basic workflow works.

### 2. Water reminder

Default 30 minutes, configurable. Count active session time; pause during lock/sleep/DND and resume without notification bursts (proposed behaviour). Display heading **Water reminder**, then character-specific joke/roast/savage line. Done schedules the next interval; Snooze defaults to five minutes (proposed, configurable). Character reacts and exits. No forced interaction.

### 3. Evening task review

Default 19:00 local time, once per day after confirmation. Show planned tasks, completed/pending counts and allow status updates. Carry unfinished tasks into the next day. If shutdown begins before review, attempt a non-blocking best-effort prompt only when feasible; never block shutdown or depend on it for persistence. If missed, recover review at next interactive session, then show current-day plan or same-day recap as appropriate. Save changes continuously. No lunch reminder in this scope.

## Proposed architecture (subject to feasibility test)

Python 3.12 + PySide6 for dashboard, tray, scheduler and dialogue; SQLite for local tasks and daily plans; Godot 4 for 3D rendering, AnimationTree and transparent overlay; Blender for rigging and custom clips; local named pipe IPC with restricted access. Evaluate Godot transparent Windows rendering, click-through, multi-monitor and resource usage before committing. Package Python via PyInstaller and renderer via Godot Windows export. No build commands are claimed working for this redesign yet.

## Proposed folder structure

```text
DexMate/
  README.md
  CHANGELOG.md
  SECURITY.md
  main.py
  requirements.txt
  config/
  src/dexmate/
    core/
    platform/windows/
    ui/
    reminders/
    tasks/
    planner/
    database/
    dialogue/
    animation/
    ipc/
  renderer/godot/
    project.godot
    scenes/
    scripts/
  assets/characters/
    deadpool/
    spider_man/
    iron_man/
    goku/
    kakashi/
  assets/dialogues/
  assets/effects/
  playground/
  tests/
  scripts/
  packaging/
  docs/
  output/
```

Each character pack: model.glb, character.json, rig mapping, animations, expressions, dialogue files and asset licence/provenance. Folder names are proposed, not a claim that these assets exist. Keep old prototype in a separate archive or Git branch.

## Acceptance gates

- [ ] First rigged character approved visually.
- [ ] Genuine Spider-Man web swing, upside-down descent, wall crawling and superhero landing; varied entrance and exit.
- [ ] Character-specific jokes, reactions and no frequent repeats.
- [ ] All five characters pass the same animation quality gate.
- [ ] Tray-only startup, double-click dashboard, close-to-tray, clean exit.
- [ ] Transparent overlay does not steal typing focus; fullscreen/DND works.
- [ ] First daily session opens planning; select 3 or 5; restart restores plan.
- [ ] Water interval configurable; Done/Snooze work; explicit reminder title.
- [ ] 19:00 review once per day; pending tasks carry forward; missed review recovered.
- [ ] Lock/sleep/restart/day rollover tested with simulated clock and real Windows sessions.
- [ ] Offline operation, persistence, CPU/GPU/RAM and Windows package verified.

## Next session — start here

1. Evaluate lawful rigged 3D model sources and choose the first character (Spider-Man, confirmed).
2. Prove a transparent Windows 3D overlay with one rigged Spider-Man model and web-swing/landing clips.
3. Demonstrate a full entrance → skill → labelled water reminder + funny line → reaction → exit sequence for approval.
4. Implement tray/background lifecycle, then scale approved character pipeline and complete the three reminder workflows.

## Open decisions and limitations

Five-character roster, Godot/PySide6 split, five-minute snooze, active-session timing and due-date tie-breaker are proposed defaults. See Task 01 README for the separate procedural preview; Windows testing has not been performed. Actual character licensing, rig quality, animation availability, overlay compatibility and performance remain blockers to verify. Shutdown prompting is best effort. No OneNote, lunch reminder, extra characters or extra reminder categories in the initial scope.
