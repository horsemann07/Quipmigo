"""Synthetic native-Qt reminder smoke with local persisted water entries.
No real user data or Windows renderer. Optional screenshot output directory.
"""
import os,sys,tempfile
from uuid import uuid4
from pathlib import Path
from datetime import date,timedelta
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from desktop.host import Host
from tasks.reminders import Reminder
from tasks.hydration import HydrationStore
from tasks.store import TaskStore,day

app=QApplication([])
app.setQuitOnLastWindowClosed(False)
out=Path(sys.argv[1]) if len(sys.argv)>1 else None
if out:out.mkdir(parents=True,exist_ok=True)

def capture(widget,name):
    widget.show();app.processEvents()
    if out:assert widget.grab().save(str(out/(name+'.png')))

with tempfile.TemporaryDirectory() as tmp:
    h=Host(app,Path(tmp),False);h.schedule_timer.stop()
    def begin(event='water',scheduled=True,for_day=''):
        item=Reminder(event,for_day) if scheduled else None
        # Mock only the unavailable WebEngine display; use actual host start,
        # fallback, scheduler state, popup and response handlers.
        with patch.object(h,'ensure_overlay',side_effect=lambda:setattr(h,'overlay',Mock())),patch('desktop.host.fullscreen_active',return_value=False):
            assert h.start(event,scheduled=item)
        if scheduled:h.scheduler.started(item)
        h.native_fallback('Synthetic renderer fallback')
        assert h.popup.isVisible()
    def complete(expected,filename=None):
        h.respond('done')
        assert h.hydration.summary()['total_ml']==expected
        h.respond('done') # accidental second callback must not log again
        assert h.hydration.summary()['total_ml']==expected
        if filename:capture(h.popup,filename)
        QTest.qWait(900)
        assert not h.busy
    begin();capture(h.popup,'water-empty');assert '+250 mL' in h.popup.done.text()
    h.change('water_serving_ml',325)
    complete(250,'water-quarter-recorded') # snapshot matches displayed amount
    h.change('water_serving_ml',250)
    for amount,filename in ((500,'water-half'),(750,'water-threequarter'),(1000,'water-full'),(1250,'water-over-litre')):
        begin();complete(amount,filename)
    for action in ('snooze','dismiss'):
        begin();h.respond(action);assert not h.busy
        assert h.hydration.summary()['total_ml']==1250
    begin(scheduled=False);h.respond('done');assert h.hydration.summary()['total_ml']==1250
    assert not h.busy
    h.log_water();assert h.hydration.summary()['total_ml']==1500
    assert HydrationStore(TaskStore(Path(tmp)/'tasks.sqlite3')).summary()['total_ml']==1500
    with patch('desktop.host.QMessageBox.question',return_value=__import__('PySide6.QtWidgets',fromlist=['QMessageBox']).QMessageBox.StandardButton.Yes):
        h.undo_water()
    assert h.hydration.summary()['total_ml']==1250
    # A fresh reminder has the current total and the newly configured serving.
    begin();capture(h.popup,'water-current');h.respond('dismiss')
    for event in ('movement','morning','evening','entertainment'):
        begin(event,scheduled=False)
        assert '1.25 L' in h.popup.water_summary.text()
        capture(h.popup,event);h.respond('dismiss')
    old=(date.today()-timedelta(days=1)).isoformat()
    h.hydration.record(500,old)
    begin('evening',True,old)
    assert old in h.popup.water_summary.text() and '0.5 L' in h.popup.water_summary.text()
    capture(h.popup,'evening-recovered');h.respond('dismiss')
    # Deadline banner and its hydration context.
    t=h.tasks.add('Verify build',day())
    assert h.start_deadlines(h.tasks.due_soon(),day())
    capture(h.popup,'deadline');h.respond('dismiss')
    h.dashboard.stack.setCurrentIndex(0);h.dashboard.resize(1050,850);capture(h.dashboard,'dashboard')
    h.change('theme','light');begin();capture(h.popup,'water-light');h.respond('dismiss')
    h.quit()
print('PASS: graphics, scheduled Done, amount snapshot, duplicate callback, preview/snooze/dismiss, manual log/undo, persistence, historical evening total, deadline and light theme.')
