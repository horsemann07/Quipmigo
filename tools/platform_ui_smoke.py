"""Qt source smoke with disposable data; no invasive native actions."""
import os, sys, tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication, QSystemTrayIcon
from desktop.host import Host
from desktop.platforms import platform_api
app=QApplication([])
app.setQuitOnLastWindowClosed(False)
with tempfile.TemporaryDirectory() as d, patch.object(QSystemTrayIcon,'isSystemTrayAvailable',return_value=False):
    h=Host(app,Path(d),safe=True)
    h.schedule_timer.stop()
    h.show_dashboard()
    app.processEvents()
    assert h.dashboard.isVisible()
    assert h.dashboard.quick_hotkey.isEnabled()==platform_api.capabilities.hotkey
    assert h.dashboard.autostart.isEnabled()==platform_api.capabilities.startup
    assert h.dashboard.fullscreen.isEnabled()==platform_api.capabilities.fullscreen
    p=h.tasks.add_project('Smoke project')
    item=h.tasks.add('Synthetic task',project_id=p)
    h.dashboard.task_page.refresh()
    assert h.tasks.get(item)['description']=='Synthetic task'
    h.hydration.record(250)
    assert h.hydration.summary()['total_ml']==250
    h.quit()
    app.processEvents()
print('PASS: dashboard, capability controls, task and hydration persistence (offscreen Qt)')
