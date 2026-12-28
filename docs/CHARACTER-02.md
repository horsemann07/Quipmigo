# Character 02 — Grogu integration

Character → Baby Yoda (Grogu), or Surprise me (both characters). Existing users keep Spider-Man selected unless they change it. The existing skill selector previews any of the 13 Grogu clips. Actual scheduled reminders always choose a fitting action, not the manual preview selection.

| Event | Animation |
|---|---|
| Water | Cup, sip, swallow |
| Movement | Grounded walk or jump |
| Morning | Playful greeting or Force levitation |
| Evening | Meditation or sleep |
| Entertainment | Force, cookie, wink, celebration |
| Done | Happy celebration gesture |
| Snooze / dismiss | Playful farewell then exit |

All reminders continue to use the existing native popup, comedy selection, task planning, water receipts, snooze, and dismissal. The full-screen hydration milestone celebration is unchanged. Previewing a skill does not log water or select daily tasks. No new database fields or scheduler changes. The cursor controls gaze and ear reactions without intercepting desktop input.

The second character uses the same pose engine on both WebGL and CPU Canvas 2D. CPU rendering is a simplified projected representation; GPU mode uses the existing procedural mesh. --cpu forces CPU rendering for both characters. Rendering stops on exit, and the host releases the WebEngine widget after its existing idle interval. If neither renderer is available, the existing native reminder fallback applies.

After rebuilding the original renderer, run py -3.12 tools/integrate_grogu.py to reattach the second character and regenerate the integrity seal. No network assets, new dependencies or packaging changes are required.

## Validation

Run scripts/test.cmd, node tools/grogu_integration_smoke.cjs (if Node installed), and .venv/Scripts/python.exe tools/grogu_qt_smoke.py for the Qt renderer smoke. The last test uses forced CPU mode, tests real visible pixels, dialogue, response, transparency and the return to Spider-Man. The Node test mocks WebGL; it exercises the 13 previews and all 15 event/response combinations. Test Windows transparency, DPI, actual GPU performance and scheduled reminder interaction on a physical Windows desktop before releasing. The experimental artwork is unofficial; third-party character distribution rights are not established.

No persistent companion mode, drag-to-feed, manual Force controls, music, or friendship levels are added. Ordinary task completion does not trigger an additional popup or animation; task review Done follows the existing animation flow.

## Local-source compatibility

This variant is merged against the supplied December 22 core.py and host.py. It retains the original language/humour dropdowns and default Mixed comedy. It does not install the Smart Mix/checklist update from the newer GitHub branch. Existing dialogue bank and all other source files are retained.

Run .venv/Scripts/python.exe tools/grogu_host_smoke.py for the real Qt host selection, persistence and hydration smoke on this local variant.
