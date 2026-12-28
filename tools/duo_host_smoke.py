"""Real Qt host integration against the dual-character build."""
import os,sys,tempfile,time
from datetime import date
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication,QSystemTrayIcon
from desktop.host import Host
from desktop.core import Settings
from tasks.reminders import Reminder
app=QApplication([]);app.setQuitOnLastWindowClosed(False)
def until(predicate,timeout=25):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        app.processEvents()
        if predicate():return
        time.sleep(.025)
    raise AssertionError('Timed out')
with tempfile.TemporaryDirectory() as temp,patch.object(QSystemTrayIcon,'isSystemTrayAvailable',return_value=False):
    h=Host(app,Path(temp),cpu=True,safe=True);h.schedule_timer.stop()
    h.change('speed','2');h.change('response_timeout',0)
    d=h.dashboard
    assert d.character_choice.count()==4
    d.character_choice.setCurrentIndex(d.character_choice.findData('duo'))
    assert h.settings.character=='duo' and d.entrance.count()==13
    d.entrance.setCurrentIndex(d.entrance.findData('W01'))
    assert Settings.load(Path(temp)/'settings.json').duo_skill=='W01'
    assert h.preview_skill()
    until(lambda:h.phase=='talk' and h.popup.isVisible())
    assert 'Tom & Jerry / Canvas 2D' in h.backend and not h.fallback
    assert h.payload['duo_scene']=='W01' and h.payload['event']=='entertainment'
    h.respond('done');until(lambda:not h.busy)
    assert h.hydration.summary()['total_ml']==0
    assert h.start('water',scheduled=Reminder('water'))
    until(lambda:h.phase=='talk' and h.popup.isVisible())
    assert 'Tom & Jerry / Canvas 2D' in h.backend and not h.fallback
    h.respond('done');until(lambda:not h.busy)
    assert h.hydration.summary()['total_ml']==250
    day=date.today().isoformat();h.tasks.add('Synthetic due task',day)
    rows=h.tasks.due_soon(day,unseen=True);assert rows
    assert h.start_deadlines(rows,day)
    until(lambda:h.phase=='talk' and h.popup.isVisible())
    assert not h.fallback and h.payload['duo_context']=='deadline'
    assert h.payload['duo_scene']=='T01'
    h.respond('dismiss');until(lambda:not h.busy)
    assert not h.tasks.due_soon(day,unseen=True)
    h.task_completed_animation()
    until(lambda:h.phase=='talk' and h.popup.isVisible())
    assert h.payload['duo_scene']=='C01'
    until(lambda:not h.busy)
    d.character_choice.setCurrentIndex(d.character_choice.findData('spider'))
    assert d.entrance.count()==14 and h.settings.entrance=='random'
    assert h.start('water')
    until(lambda:h.phase=='talk' and h.popup.isVisible())
    assert 'Tom & Jerry' not in h.backend and not h.fallback
    h.respond('dismiss');until(lambda:not h.busy)
    assert h.hydration.summary()['total_ml']==250
    h.quit();app.processEvents()
print('PASS: duo UI selection and persistence, actual Qt preview, scheduled hydration, deadline alert, task celebration, Spider-Man switch, dismissal.')
