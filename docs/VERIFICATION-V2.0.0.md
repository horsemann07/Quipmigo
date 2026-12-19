# Quipmigo 2.0.0 local verification

Date: 19 December 2026. Source based on the supplied project, with approved
Quipmigo Q branding. Environment: Linux, Python 3.12, PySide6 6.8.3 (Qt offscreen).

| Check | Result |
|---|---|
| Uploaded baseline renderer integrity | PASS |
| Updated Quipmigo renderer byte length and hash | PASS |
| Unit and source regression suite | 174/174 PASS |
| New migration, settings/history, SQLite WAL, old/new isolation and corrupt legacy DB cases | PASS |
| Installer AppId, mutex, paths, version resource source contract | PASS |
| Compact overview / settings smoke | PASS |
| Task selection / filtering / cream theme smoke | PASS |
| Evening review, tray menu, character UI smoke | PASS |
| Native event dispatch lifecycle simulation | PASS |
| Recent dashboard/tray screenshot capture | PASS (Linux offscreen, synthetic data) |
| Windows Setup EXE compilation | PENDING |
| Actual Windows fresh install, reinstall, uninstall and true cross-version upgrade | PENDING |
| Native Windows tray, icon cache, lock/power events and 3D animation acceptance | PENDING |
| Code signing, dependency vulnerability audit and character distribution rights | PENDING |

Installer source and a CI smoke recipe are included. The artifact is source
only and is not a tested native Windows binary. Existing v2.0.0 tags and
releases are unaffected. Current screenshots are from the rebranded Qt UI;
historical screenshots and research assets remain in the archive.
