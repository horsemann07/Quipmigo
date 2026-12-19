"""Headless Qt startup, concrete native event override and tray slot lifecycle."""
import os,sys,tempfile,ctypes
from ctypes import wintypes
from pathlib import Path
from unittest.mock import Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication,QSystemTrayIcon,QMenu
from PySide6.QtCore import QByteArray
from desktop.host import Host
from desktop.tray_hover import TrayHover

app=QApplication([])
app.setQuitOnLastWindowClosed(False)
with tempfile.TemporaryDirectory() as directory:
    h=Host(app,Path(directory),False)
    h.show_dashboard()
    app.processEvents()
    assert h.dashboard.isVisible()
    # Dispatch an actual ctypes MSG structure through our widget override.
    msg=wintypes.MSG();msg.message=0x0312
    h.hotkey.handle_message=Mock(return_value=True)
    result=h.dashboard.nativeEvent(QByteArray(b'windows_generic_MSG'),ctypes.addressof(msg))
    assert result==(True,0)
    h.hotkey.handle_message.assert_called_once()
    assert h.dashboard.nativeEvent(QByteArray(b'xcb_generic_event_t'),0)==(False,0)
    h.quit()
    app.processEvents()
with tempfile.TemporaryDirectory() as directory:
    h=Host(app,Path(directory),False,safe=True)
    h.show_dashboard();app.processEvents()
    assert not h.hotkey.registered and not h.session_events.active
    h.change('quick_hotkey',False);h.change('quick_hotkey',True)
    assert not h.hotkey.registered
    assert h.dashboard.nativeEvent(QByteArray(b'windows_generic_MSG'),ctypes.addressof(msg))==(False,0)
    assert 'safe mode' in h.dashboard.hotkey_status.text().lower()
    h.quit()
    app.processEvents()
tray=QSystemTrayIcon();menu=QMenu()
hover=TrayHover(tray,menu,app,enabled=False)
assert hover.metaObject().indexOfSlot('tick()')>=0
assert hover.metaObject().indexOfSlot('suppress()')>=0
hover.close()
assert not hover.timer.isActive()
print('PASS: dashboard startup, concrete native event dispatch, safe mode, registered tray timer slots and shutdown.')
