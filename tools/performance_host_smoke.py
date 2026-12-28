"""Offscreen native Qt integration of common reminder cards."""
import os,sys,tempfile,time
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication,QSystemTrayIcon
from desktop.host import Host
from desktop.performance import TITLES
from desktop.core import popup_position
from tasks.reminders import Reminder
app=QApplication([]);app.setQuitOnLastWindowClosed(False)
def until(predicate,timeout=35):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        app.processEvents()
        if predicate():return
        time.sleep(.025)
    raise AssertionError('Timed out')
def card(h,event):
    until(lambda:h.phase=='talk' and h.popup.isVisible())
    assert not h.fallback,(h.payload,h.backend)
    assert h.popup.artwork.kind==event,(event,h.popup.artwork.kind)
    assert h.popup.title.text()==TITLES[event].upper()
    assert h.popup.line.text()==h.payload['joke_text']
    a=h.area;ar=h.popup.anchor_root
    assert (h.popup.x(),h.popup.y())==popup_position((a.x(),a.y(),a.width(),a.height()),(h.popup.width(),h.popup.height()),ar)
    assert a.contains(h.popup.geometry())
    if h.payload['character']=='duo':assert ar['y']>.4 and ar['radius']>.04,ar
    assert not h.popup.symbol.pixmap().isNull()
with tempfile.TemporaryDirectory() as temp,patch.object(QSystemTrayIcon,'isSystemTrayAvailable',return_value=False):
    h=Host(app,Path(temp),cpu=True,safe=True);h.schedule_timer.stop()
    h.change('speed','2');h.change('response_timeout',0)
    d=h.dashboard
    for combo,value in [(d.character_choice,'random'),(d.language,'all'),(d.humour,'smart'),(d.speed,'auto')]:
        assert combo.findData(value)>=0
    for character in ('spider','grogu','duo'):
        d.character_choice.setCurrentIndex(d.character_choice.findData(character))
        assert h.settings.character==character
        assert h.start('water',scheduled=Reminder('water'))
        card(h,'water')
        print('PASS actual water:',character,flush=True)
        h.respond('done');until(lambda:not h.busy)
    assert h.hydration.summary()['total_ml']==750
    d.character_choice.setCurrentIndex(d.character_choice.findData('duo'))
    d.entrance.setCurrentIndex(d.entrance.findData('M01'))
    assert h.preview_skill()
    card(h,'movement')
    h.respond('done');until(lambda:not h.busy)
    d.character_choice.setCurrentIndex(d.character_choice.findData('grogu'))
    d.entrance.setCurrentIndex(d.entrance.findData('9'))
    assert h.preview_skill()
    card(h,'water')
    assert not h.popup.confirm_water.isVisible()
    h.respond('done');until(lambda:not h.busy)
    assert h.hydration.summary()['total_ml']==750
    d.character_choice.setCurrentIndex(d.character_choice.findData('random'))
    assert not d.entrance.isEnabled()
    h.quit();app.processEvents()
print('PASS shared reminder art, host dialogue, character-relative placement, automatic controls, actual and preview water accounting')
