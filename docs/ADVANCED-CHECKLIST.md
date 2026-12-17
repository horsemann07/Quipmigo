# Task 01 advanced acceptance ledger

P = implemented and structurally or functionally tested as prototype. U = supplied source, unverified. O = open; acceptance requires further work. A prototype check is not production approval.

| Group | Gate | Status | Evidence / remaining work |
|---|---|---|---|
| 01.1 | 3D geometry, GLB | P | Generated local mesh and GLB structural tests |
| 01.1 | Connected surface and weights | P | Single watertight connected body, inverse binds, normalized weights |
| 01.1 | Finger articulation | P | 20 two-segment finger/thumb joints, gesture poses |
| 01.1 | Mask lenses | P | Two rotational controls, not facial morphs |
| 01.1 | Approved character artwork/provenance | O | Professional rights-cleared source and approval needed |
| 01.1 | Clean skin deformation, fine textures | O | Procedural proxy needs artist review, edge/weight polish |
| 01.2 | 21 local motion clips | P | Authored keys; not mocap |
| 01.2 | 13 entrance paths | P | Existing authored timelines, selected smoke scenarios |
| 01.2 | Left/right web swing, two-anchor effect | P | Anchor-based interpolation, dual anchor in slingshot |
| 01.2 | Physically simulated web tension | O | Rope dynamics and anchor constraints absent |
| 01.2 | Natural foot/hand contact and IK | O | Contact locking/IK absent; no quality claim |
| 01.2 | Animation transition quality | O | Existing interpolated pose blends, professional polish pending |
| 01.3 | Body/hand talking gestures | P | Clip-based movement |
| 01.3 | Done, snooze, dismiss | P | Simulated response cycle, hanging-specific clips |
| 01.3 | Expressions | P | Lens tilt and head/body gestures; full emotion library open |
| 01.3 | Advanced facial controls and voice | O | Facial morphs and optional TTS absent |
| 01.4 | Five personalities, 250 unique lines | P | Authored bank, uniqueness/filter tests |
| 01.4 | Humour/language controls, escalation | P | English/Hinglish, friendly/savage, repeat snooze escalation |
| 01.4 | History | P/U | Python atomic persistence tested; browser fallback tested; actual file-origin persistence unverified |
| 01.4 | Comedy approval, larger strict pools | O | User review, Hindi bank if requested, more curated content |
| 01.5 | Python and browser checks | P | See verification |
| 01.5 | Godot inspector | U | Source only; native import/animations not run |
| 01.5 | Windows GPU, frame pacing, overlay | O | Requires Windows runtime; no hardware test |
| 01.5 | Spider-Man visual acceptance | O | User approval mandatory |
| 01.6 | Deadpool/Iron Man/Goku/Kakashi profiles | P | Existing plans and expanded dialogue |
| 01.6 | Remaining four finished models and clips | O | Start after approved Spider-Man; no placeholder model count inflation |

Next gate: inspect the new Spider-Man prototype, replace proxy with a suitable rights-cleared model, validate rig/retargeting, animate three benchmark entrances and exits with real contacts and approve them on Windows before extending the roster.
