# DexMate Task 01 — Advanced engineering package (v0.2)

This is a cumulative replacement of the **standalone Task 01 package**, not a patch for the old Windows PNG-based desktop application. It preserves the original rig, preview, profiles, tests and product baseline. Spider-Man is the first benchmark; the other four characters stay at profile/dialogue level until quality approval. **Not a completed production character pack.**

## Start here (Windows)

1. Extract this ZIP to a separate folder, e.g. `C:\Users\ragha\workspace\personal\DexMate-Task01-Advanced`.
2. Double-click `playground\Spider-Man-Advanced.html` in Edge or Chrome. Offline, no compilation or install required. The browser prefers WebGL2, falling back to CPU-rendered 3D (may be slow).
3. Choose Water reminder, Web swing — left to right, and Normal playback. Perform. Try Done/Snooze/Dismiss. Test the right swing, upside-down descent, slingshot, wall/ceiling and other scenes. Inspect individual clips, including hang wave, hang facepalm, thumbs up and slow clap.
4. Select English or Hinglish and Friendly/witty or Roast/savage, or leave Mixed. The preview remembers joke IDs in browser local storage when the browser allows it; otherwise it explicitly uses session history. No data leaves the machine. Reset joke history clears that browser bank. Repeated snooze increases intensity only if not set to Friendly.
5. The old preview remains `playground\Spider-Man-Lab.html`. The new preview uses different data; do not mix the two rigs.

## New engineering capabilities

- Connected procedural body mesh: 13,374 vertices, 26,744 triangles, one closed surface, four normalized joint weights per vertex. GLB contains an actual glTF skin and inverse bind matrices, mesh colors, decorations and animation tracks. Browser performs linear blend skinning. The mesh is still an approximate fan-style proxy; painted color regions, deformation and mask details need artistic review.
- 37 articulated joints: original 15, 20 two-segment finger/thumb joints, two rotating lens controls. Finger curl/point/web gesture poses and simple lens tilts are keyed. Not a professional finger rig or facial morph system.
- 21 motion clips (five new: laugh, thumbs_up, slow_clap, hang_wave, hang_facepalm), 13 entrance choreographies. Swing arc now follows an anchor-based polar interpolation; two web anchors in slingshot wind-up; hanging-specific reactions. Not dynamic rope physics, full inverse kinematics or contact-locked motion.
- 250 distinct authored dialogue entries across five personalities, including 144 new lines compared with baseline. Language/intensity tagging, bounded history, nonrepeat until pool exhaustion, escalation, JSON persistence in Python and browser storage when allowed. Old jokes included under Mixed. The Spider-Man strict language/intensity pools have at least two entries per event; other characters have at least one, so strict filters can repeat after exhaustion. Not professional comedy or voice approval.
- Optional native Godot 4 **model inspector source**, not a desktop overlay. Godot executable is unavailable here; import/run remains unverified.

## Source and rebuild

Python 3.12 recommended. Generated assets/HTML are included, so regeneration is optional. From package root:

```powershell
py -3.12 -m unittest discover -s tests -v
```

To regenerate only (requires numpy and scikit-image; use an approved environment):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy scikit-image
.\.venv\Scripts\python.exe tools\build_advanced.py
.\.venv\Scripts\python.exe tools\build_dialogue_bank.py
.\.venv\Scripts\python.exe tools\build_advanced_preview.py
Copy-Item assets\spider_man_advanced.glb godot\assets\spider_man_advanced.glb -Force
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Godot: open `godot/project.godot` with Godot 4, allow GLB import, press F5 to run the main scene, inspect imported clip names and rotate model. This source is untested here. No background operation, scheduling, IPC, tray or native overlay implemented in this package. See official Godot documentation: https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html and https://docs.godotengine.org/en/stable/classes/class_animationplayer.html.

## Files

- `assets/spider_man_advanced.glb`: new connected skin model with animations.
- `assets/advanced_rig.json`: geometry, weights, bind coordinates, clips, entrance data.
- `assets/dialogue_bank.json`: tagged joke bank; earlier `dialogues.json` preserved.
- `src/advanced_behavior.py`: filtered selector with atomic, local single-process history storage; independent of browser.
- `tools/build_advanced.py`, `build_dialogue_bank.py`, `build_advanced_preview.py`: generators.
- `tools/advanced_smoke.py`: optional Playwright Chromium test. Browser environment here blocks navigation; loads embedded content via set_content. Real browser storage persistence cannot be confirmed in that mode.
- `godot/`: native model inspector starter, source only, not compiled or verified.
- `docs/ADVANCED-CHECKLIST.md`, `docs/ADVANCED-VERIFICATION.md`, `docs/UNIT-TEST-RESULTS.txt`: acceptance and verification. `docs/PRODUCT-BASELINE.md`: three main tasks and reminder scope. `docs/BASELINE-README.md`: earlier package history.

## Release gate

Do not merge into the installed Windows application yet. A rights-cleared professional Spider-Man model, deformation/IK/contact and web-motion polish, real Godot import/desktop performance and user visual approval remain mandatory. No claim that character IP is cleared. No downloaded third-party assets included. The remaining four characters' models and bespoke animations remain pending by design. Task 02 and Task 03 are unchanged and out of scope.
