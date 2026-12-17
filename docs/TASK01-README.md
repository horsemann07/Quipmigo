# DexMate Task 01 — Cinematic v0.3.1: edge crawl correction

Open `playground/Spider-Man-Cinematic.html` and choose **Left wall crawl** or **Right wall crawl**. Both start below the preview, climb its actual side edge with alternating hand/foot IK targets, crouch, push off, follow a gravity-based inward jump, land and recover before the reminder appears. Other entrance implementations and the generated model remain unchanged.

- Edge positions use the same viewport projection as the CPU and WebGL renderers; the wall plan updates when its aspect ratio changes.
- Stance targets are stationary during each limb's planted phase; swing limbs retract and reach. Wrist/ankle contact targets approximate palms/toes rather than exact mesh collision.
- Verified: 19 Python tests; Chromium CPU preview, both sides at three viewport configurations including wider stage, IK endpoint checks, jump, reminder, Done/Snooze and exits. See `docs/EDGE-BROWSER-RESULTS.txt` and `docs/EDGE-UNIT-RESULTS.txt`.
- Native Windows overlay, GPU execution and final visual approval are not verified. This is a browser-stage correction, not an installed desktop release.

## Previous v0.3 baseline (historical)

# DexMate Task 01 — Cinematic motion V0.3

**Generated character only. No third-party models, downloads or asset searches.** This cumulative standalone Task 01 package preserves V0.1/V0.2 assets and previews. Spider-Man remains the benchmark. The user's decision is to enhance our existing procedural character instead of looking for another model. The installed Windows application is unchanged.

## Run now

1. Extract to a new directory. Open `playground/Spider-Man-Cinematic.html` in Edge or Chrome (offline; no install or compile).
2. Select **Water reminder** and **Web swing · left to right**, then Perform. Watch the web extend, attach, swing, release and land. Try Done or Snooze to see an exit.
3. Try right-to-left, upside-down descent, superhero drop, web zip, double-web slingshot, wall/ceiling crawling, backflip, running slide and acrobatics. Surprise me shuffles entrances.
4. Select Half speed for visual inspection. Drag the entrance timeline slider to scrub any pose; this pauses the performance until Perform is pressed again. The phase display explains what is being rendered. Choose a language and humour intensity as before.
5. Previous standalone previews remain in `playground/` for comparison. `docs/cinematic-*.png` are real screenshots from the CPU browser test, not reference illustrations.

## New work in V0.3

- Connected 37-joint generated model retained, with mesh-painted suit web patterns, revised colours and removal of floating mask-web tubes. GLB and JSON provided. No new third-party character model.
- Left/right swing: fixed-step (240 Hz) planar pendulum under gravity/damping; fixed anchor; active wrist is constrained to the rope endpoint in the screen plane; web extension on shooting; release inherits numerically measured root velocity; gravity-driven flight with tuck/extension poses; staged impact and recovery. Web length 3.18 stage units. The release is tuned to land within the stage. No rigid-body collision solver or fully 3D rope simulation.
- Hero drop: gravity-driven free fall and contact-aware crouch/recovery. Hanging: controlled web payout and retraction; gentle sway and hanging-specific reactions. Slingshot and zip: authored pull/release trajectories and dual web effects; not a physical elastic solver.
- Walking/running: sagittal two-link leg solve, alternating stance/swing targets, counter-swing arms and approximate sole-height correction. Wall crawl: hand-to-edge horizontal constraint and push-off; ceiling crawl: top contact approximation and staged transfer to descent. These are not full multi-contact IK, collision detection or motion capture.
- All 13 entrance selections remain. Acrobatics retains enhanced legacy choreography. Motion timeline, phase/rope/velocity display, half-speed inspection, compatible hanging and ground reactions, and multiple exit styles. Dialogue bank and repeat prevention retained.
- Runtime motion is authored in JavaScript and rendered in the standalone browser lab. The GLB contains the 21 original local clips, not the cinematic runtime trajectories. Godot inspector from V0.2 remains unverified and is not the new runtime. No native transparent overlay or system tray yet.

## Verification

Python: `py -3.12 -m unittest discover -s tests -v` (19 tests passed here). Browser: `tools/cinematic_smoke.py` requires Playwright + Chromium; run with `CHROMIUM_PATH` set to your Chromium executable if needed. All 13 plans sampled at 101 times each; both swing directions pass planar wrist-to-anchor length tolerance, and standing landing support checks pass. CPU 3D playback tested for left swing and inverted descent including Water reminder/Evening task review and Done/Snooze exit. Right swing and other plans numerically sampled, not all played live. GPU/Windows and professional aesthetic acceptance remain unverified. See `docs/CINEMATIC-BROWSER-RESULTS.txt`, `docs/CINEMATIC-UNIT-RESULTS.txt`, `docs/CINEMATIC-CHECKLIST.md`.

## Optional regeneration

Existing generated files require no dependencies. To rebuild model, use Python with numpy and scikit-image, from package root:

```powershell
py -3.12 tools\build_cinematic_model.py
py -3.12 tools\build_cinematic_preview.py
py -3.12 -m unittest discover -s tests -v
```

The cinematic builder reads the shipped Advanced HTML and rig and embeds the new model/runtime. The existing Godot inspector remains separate. No network requests by the preview. Browser history behaves as in V0.2.

## Next gate

Visual review with the generated model, followed by improvements to any specific unsatisfactory motion. User acceptance, full natural skin deformation, voice synchronization, deeper contact IK, remaining four characters and native Windows integration remain open. Do not substitute another asset unless requested. No claim of cleared third-party character IP; distribution rights are separate from technical prototyping. Task 02 (tray/desktop UI) and Task 03 (morning/water/evening reminders) remain the agreed later scopes.
