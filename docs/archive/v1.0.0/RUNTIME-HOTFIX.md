# DexMate 1.0.0 runtime hotfix (1.0.1 patch)

Extract into the existing DexMate root, replacing the matching files. Exit DexMate first. No database or settings changes. The displayed application version remains 1.0.0 for this patch.

- Explicit JSON text snapshots from JavaScript to Qt; invalid snapshots are not treated as progress.
- Missing status for 8 seconds, or entrance timeout (15 seconds normal speed, 30 at half speed): remove the animation view and display native reminder fallback. Fallback uses the bundled comedy bank, with independent selection (not shared shuffle history).
- Response and exit timeout: hide/release the renderer; ignore duplicate response clicks. Stop performance destroys the active view, rather than reusing a possibly stuck renderer.
- Dialog display no longer depends solely on the hidden HTML dialog flag during talk. Unanswered reminders use the existing configurable timeout (45 seconds default; set 15 for testing).
- Reduce per-vertex allocations and high-DPI rendering resolution; relax frame delta cap so slow rendering does not prolong animation disproportionately. CPU fallback still uses triangle rendering; native FPS not measured.
- Preserve CSP and update renderer integrity manifest. No security controls disabled. Includes previous Windows launch/build script fixes.

Tests: 94 Python tests passed, browser CPU upside-down descent -> JSON dialogue -> dismiss -> exit -> idle passed, browser CSP negative test passed. Windows Qt integration and GPU FPS remain unverified. Renderer source HTML is patched directly; do not regenerate it using the legacy build_desktop_overlay.py without reapplying this hotfix.
