# v0.3.1 wall crawl correction

- [x] Left and right climbs follow actual preview edges.
- [x] Alternating hand and foot IK targets.
- [x] Climb from below the stage, crouch and push off.
- [x] Inward gravity-based jump and landing before dialogue.
- [x] CPU browser playback for both sides; resize geometry checked.
- [ ] Exact mesh collision, full 3D wall physics and user visual approval.
- [ ] Native Windows overlay and GPU validation.

## Previous v0.3 checklist

# Task 01 V0.3 — Acceptance ledger

P = implemented at prototype level; S = sampled numerically; B = browser playback smoke-tested; O = open. No artistic approval is inferred.

| Gate | Status | Evidence / limits |
|---|---|---|
| Retain generated model, improve suit | P | 37-joint mesh-painted suit, local GLB export; structural test |
| Fixed-anchor swing left / right | P/S; left B | 240 Hz planar pendulum, 3.18-unit projected rope; max measured error < 1e-7 |
| Web shoot and release | P/S/B | Extending line from wrist, detached flight |
| Momentum and gravity | P/S/B | Release root velocity, ballistic flight, staged landing |
| Hero drop | P/S | Gravity-driven descent, approximate foot support |
| Upside-down descent / sway / climb exit | P/S/B | Controlled payout, pose-specific response, retraction |
| Web zip and slingshot | P/S | Authored acceleration, two tethers in wind-up; not elasticity solver |
| Wall crawl left/right and push-off | P/S | Projected hand constraint; not all-limb IK |
| Ceiling crawl & descent | P/S | Top contact approximation, transfer to web |
| Walk, run, slide, backflip | P/S | Sagittal leg solve, stance targets, approximate sole correction; not exact foot locking |
| Acrobatics | P/S | Enhanced legacy choreography |
| Grounded pose recovery | P/S | Approximate support height; not real collision or full body IK |
| Timeline scrub / half speed | P/B | Scrub screenshot captures; speed selector inherited |
| Reminder heading, gestures, humour | P/B | Water and evening playback, 250-line bank preserved |
| Advanced facial animation & voice | O | Basic lens poses only |
| Model visual quality and natural motion acceptance | O | User visual review, polish as needed; generated asset retained per instruction |
| Native GPU/Godot/Windows | O | No native run; original inspector only |
| Remaining four characters | O | Profiles only; benchmark first |
| Task 02 and 03 | O | Not part of this package |
