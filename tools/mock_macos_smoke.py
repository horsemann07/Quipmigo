"""Offscreen integration smoke: real dashboard and scheduler, stub renderer."""
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from desktop import platforms
from desktop.platforms.mock_macos import MockMacPlatform
platforms.platform_api = MockMacPlatform()
from PySide6.QtWidgets import QApplication
from desktop.host import Host

app = QApplication([])
app.setQuitOnLastWindowClosed(False)
with tempfile.TemporaryDirectory(prefix='quipmigo-mock-test-') as temp:
    h = Host(app, Path(temp))
    h.schedule_timer.stop()
    h.show_dashboard()
    h.dashboard.stack.setCurrentIndex(h.dashboard.stack.count()-1)
    app.processEvents()
    assert h.dashboard.isVisible()
    assert 'SIMULATOR' in h.dashboard.windowTitle()
    assert not h.session_events.registered
    assert not h.dashboard.autostart.isEnabled()
    assert not h.dashboard.quick_hotkey.isEnabled()
    assert not h.tray_available
    h.settings.morning_enabled = True
    h.settings.morning_triggers = ['unlock']
    h.settings.morning_time = '10:00'
    h.settings.evening_enabled = True
    h.settings.evening_time = '19:00'
    h.settings.evening_triggers = ['lock']
    h.settings.water_enabled = False
    h.settings.movement_enabled = False
    with patch.object(h, 'start', return_value=False) as start:
        h.simulation.clock.set_time(10, 0)
        h.simulate_event('startup')
        assert not start.called
        h.simulate_event('lock')
        assert h.scheduler.locked
        h.simulate_event('unlock')
        assert start.call_args.args[0] == 'morning'
        h.reviews.skip('morning', h.local_now().date().isoformat())
        h.simulation.clock.set_time(19, 0)
        h.simulate_event('lock')
        assert h.reviews.pending() == h.local_now().date().isoformat()
        h.simulate_event('unlock')
        assert start.call_args.args[0] == 'evening'
        h.reviews.skip('evening', h.local_now().date().isoformat())
        h.settings.water_enabled = True
        h.settings.water_minutes = 1
        h.simulate_advance(1)
        assert start.call_args.args[0] == 'water'
        h.simulate_event('shutdown')
        assert h.scheduler.locked
        h.simulate_event('startup')
        assert not h.scheduler.locked
    h.quit()
    app.processEvents()
print('PASS: macOS simulator dashboard, daily events, accelerated water timer, shutdown/startup (renderer stubbed)')
