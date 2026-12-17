# DexMate — Task 01 / 3D character experience

**Status: engineering foundation and Spider-Man motion lab; NOT a completed Task 01 release.**

This is a standalone work package. Keep the previous DexMate installation and source intact. No old sprite assets have been overwritten. Spider-Man is the first benchmark; Deadpool, Iron Man, Goku and Kakashi follow only after that benchmark passes visual approval. The three reminder workflows and tray/dashboard are Task 02/03, not implemented here.

## Try it first (Windows)

1. Extract the ZIP to a new folder, e.g. `C:\Users\ragha\workspace\personal\DexMate-Task01`.
2. Open `playground\Spider-Man-Lab.html` in Edge or Chrome. No Python, server, network, install, or PowerShell script is needed. The file embeds the rig and dialogue data. WebGL2 is preferred; a simplified CPU 3D renderer is available when WebGL2 is not available.
3. Select **Water reminder** and **Web swing · left to right**. Press **Perform**. Try Done, Snooze, and Dismiss to see reactions and exits. These are simulated responses, not actual scheduled reminders.
4. Try **Upside-down web descent**, then the other entrances. Choose Surprise me to exercise the shuffle. Choose an individual clip and Inspect clip to review motion independently. Stop/reset hides the proxy.
5. Try the morning/evening event labels and Just for fun. No task database or live desktop window is connected.

If a corporate browser blocks local HTML, use an approved personal machine or an approved local preview workflow; do not bypass IT policy.

## What exists

- A procedural segmented Spider-Man fan-style engineering proxy in GLB form: 15 parented animated joints, 26 geometry batches, 16 local motion clips. The asset contains 3D meshes and node rotation animation channels; **it is not a continuous skinned humanoid rig, is not licensed Marvel artwork, and has no individual fingers or facial blendshapes.** It must be replaced before final quality approval or distribution.
- 13 scripted scene choreographies with root position, rotation, time and web anchors. Scene paths are authored, not physically simulated. These scene timelines are in `assets/rig.json`; the local clips (not the scene trajectories or effects) are also in the GLB.
- 16 clips: idle, web_swing, web_zip, web_descent, crawl, run, walk, flip, land, wave, point, shrug, facepalm, clap, celebrate, peek. Several share poses; do not count scene variants as distinct professional motion-capture clips.
- Five roster profiles and 106 distinct authored dialogue lines (38 Spider-Man, 17 each of other four), English and some Hinglish; no dedicated Hindi bank. Shuffle-without-replacement per event and character; avoid immediate repeats across bag refill. Session-only history. No fake user surveillance. Humour quality still needs user review. No voice or separate humour-intensity control yet.
- Simulated event lifecycle: entrance, labelled dialogue, idle/gesture, response, reaction, random compatible exit, hide. For upside-down scenes, the web attaches near the ankle, and exit is upward. The CPU fallback omits fine mask web geometry. Browser lab and Python selector are parallel implementations; not yet integrated with the old desktop app.

## Spider-Man entrance matrix

| Scene | Choreography | Status |
|---|---|---|
| swing_left / swing_right | Opposite-side swing, flip, crouch recovery | Scripted proxy |
| upside_down | Top-down inverted descent, hover, upward exit | Scripted proxy |
| hero_drop | Drop from top, land, recover | Scripted proxy |
| wall_left / wall_right | Screen-edge climb, jump and land | Scripted proxy |
| web_zip | Web-assisted traverse, flip, land | Scripted proxy |
| slingshot | Wind-up, launch and landing; single visible web per segment | Scripted proxy |
| backflip | Run and flip | Scripted proxy |
| peek | Screen-edge peek and walk in | Scripted proxy |
| ceiling | Inverted crawl and descent | Scripted proxy |
| run_slide | Run, lower body, recover | Scripted proxy |
| acrobatics | Two flips and landing | Scripted proxy |

## All Task 01 subtasks / quality gates

| Subtask | Current status | Remaining acceptance |
|---|---|---|
| 01.1 model, rig and textures | Procedural proxy + generated GLB | Approved recognizable model, provenance, skinned body, finger/face rig, proportions, materials |
| 01.2 Spider-Man signature skills | 13 choreographies; 16 clips | Custom keyframe/mocap polish, foot/hand contact, web tension and two-anchor slingshot, natural motion transitions, no clipping |
| 01.3 expressions and reactions | Head and body gestures, simulated reactions | Animated mask lenses, hand poses, breathing, nuanced emotion, proper inverse kinematics, reaction compatibility for hanging |
| 01.4 jokes and randomization | Five profiles and 106 authored lines; shuffle tested | Humour review, more curated lines, configurable intensity/language, persisted history, optional voice, escalation rules |
| 01.5 benchmark approval | Browser CPU smoke passed | User approves professional model and choreography; Godot/Windows overlay feasibility and real frame pacing |
| 01.6 remaining four characters | Profiles and signature plans only | Rights-cleared models, character-specific animation, expressions, exits, acceptance tests per character |

## Other four character performance plans

| Character | Entrances | Signature action | Exit/reactions |
|---|---|---|---|
| Deadpool | Moonwalk, dance, sneak, dramatic tumble | Fourth-wall comedy, slow clap, dramatic flop | Dance off, mock defeat, wave |
| Iron Man | Repulsor flight, armored drop, hover | Hologram, scan, arm repulsor gesture | Thruster departure, approving nod |
| Goku | Instant transmission, flight, acrobatic landing | Energy aura, martial arts combo, victory pose | Teleport, fly out, fist pump |
| Kakashi | Smoke teleport, ninja dash, drop | Hand signs, reading, clone gag | Smoke vanish, dash, disappointed glance |

These are specifications, not animation assets. No substitute recolours are provided.

## Rebuild and verify

Python 3.12+ (standard library; no package installation required for generation or unit tests):

```powershell
py -3.12 tools\build_rig.py
py -3.12 tools\build_preview.py
py -3.12 -m unittest discover -s tests -v
```

Optional browser test: install Playwright in an approved test environment, provide `CHROMIUM_PATH` pointing to a Chromium executable and run `python tools/browser_smoke.py`. The script uses embedded HTML content rather than direct file navigation. The exact flags are for test rendering, not normal browser use. Do not install anything just to open the preview.

## Native renderer integration (planned)

Import `assets/spider_man_proxy.glb` into Godot 4 as a scene; inspect the animation player and local motion clips. The browser lab is not a Godot project. Root paths, anchor attachments and sequencing must be implemented in the actual Godot renderer. For a replacement skinned GLB, retarget to a verified humanoid skeleton, check animation import, add skin/facial controls, and drive animation through AnimationPlayer/AnimationTree. The final pipeline needs true joint blending, IK, motion review and transparent overlay testing. Do not copy the old PNG renderer into the new code path.

## Asset candidates and rights

These are research leads only, not included files or independently verified permissions:
- Arjun P Krishna, Rigged Spider-Man 3D model: https://sketchfab.com/3d-models/rigged-spider-man-3d-model-free-download-a84d93e9a85d4a09ac4794532c84286c
- Molon Modeler, Swing To Land (Spider-Man Rig Update!): https://sketchfab.com/3d-models/swing-to-land-spider-man-rig-update-0d96e6c62dee412d9249ee992ef45259
- Godot import formats: https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html
- Godot AnimationTree: https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html

Model listings display attribution licences, but that does not establish Marvel character/IP clearance. Review uploader rights, source provenance, intended use and attribution before acquisition, integration or redistribution. No downloads from the above sources are bundled. The included proxy uses locally generated geometry, but Spider-Man is still third-party IP.

## Next acceptance session

Review left/right web swing, upside-down descent and landing with a suitable skinned Spider-Man model first. Do not expand the other four models until the benchmark is approved. Then complete remaining Task 01 gates before Task 02 (system tray, native overlay and dashboard) and Task 03 (morning plan, 30-minute configurable water reminder, 7 PM/shutdown best-effort review).

See `docs/PRODUCT-BASELINE.md` for the updated overall plan and `docs/VERIFICATION.md` for actual test results and limitations.
