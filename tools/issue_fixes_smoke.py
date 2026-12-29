"""Qt offscreen integration: real DB/UI, synthetic reminder state, no native lock."""
import os, sys, tempfile, time
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication,QSystemTrayIcon,QDialog
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from desktop.host import Host
from desktop.tasks_ui import PlanDialog, ReviewDialog, TaskDialog
from tasks.reminders import Reminder
from tasks.store import day
app=QApplication([]);app.setQuitOnLastWindowClosed(False)
with tempfile.TemporaryDirectory() as tmp,patch.object(QSystemTrayIcon,'isSystemTrayAvailable',return_value=False):
    h=Host(app,Path(tmp),safe=True);h.schedule_timer.stop()
    h.dashboard.show();app.processEvents()
    task=h.tasks.add('Original',priority='high')
    h.choose_plan(for_day=day(),scheduled=True);d=h.plan_dialog
    d.items.setCurrentRow(0);assert d.edit_button.isEnabled()
    def edit(dialog):
        dialog.description.setText('Edited from review');dialog.save()
        return QDialog.DialogCode.Accepted
    with patch.object(TaskDialog,'exec',edit):d.edit_task()
    assert h.tasks.get(task)['description']=='Edited from review'
    assert task in d.selected()
    d.done(PlanDialog.SNOOZE)
    assert not h.reviews.overview(day())['morning_skipped']
    assert h.scheduler.retry[Reminder('morning',day())]>time.monotonic()
    h.tasks.save_plan([task]);h.reviews.request(day(),'time');h.open_review(day(),scheduled=True);r=h.review_dialog;r.list.setCurrentRow(0)
    assert r.edit_button.isEnabled()
    r.list.item(0).setCheckState(Qt.CheckState.Checked)
    def edit_evening(dialog):
        dialog.description.setText('Evening edit');dialog.save()
        return QDialog.DialogCode.Accepted
    with patch.object(TaskDialog,'exec',edit_evening):r.edit_task()
    assert h.reviews.items(day())[0]['description']=='Evening edit'
    assert task in r.checked()
    r.done(ReviewDialog.SNOOZE)
    assert h.reviews.pending()==day()
    assert h.scheduler.retry[Reminder('evening',day())]>time.monotonic()

    # Actual scheduled confirmation: scheduler in-flight deliberately absent,
    # reproducing the old guard which silently skipped the write.
    def water(action,receipt,scheduled=True):
        h.busy=True;h.fallback=True;h.responding=False;h.payload={'event':'water'}
        h.scheduled=Reminder('water') if scheduled else None
        h.scheduler.inflight=None;h.water_receipt=receipt;h.water_amount=250
        h.water_logged=False;h.water_milestone=0;h.area=app.primaryScreen().availableGeometry()
        h.respond(action)
        if h.busy:h.finish()
        app.processEvents()
    water('done','one')
    assert h.hydration.summary()['total_ml']==250
    assert h.dashboard.water_ml_label.text()=='250 mL recorded'
    water('done','one');assert h.hydration.summary()['total_ml']==250
    water('snooze','two');water('dismiss','three')
    water('done','preview',False);assert h.hydration.summary()['total_ml']==250
    water('log_water','explicit',False);assert h.hydration.summary()['total_ml']==500
    h.log_water();h.log_water();app.processEvents()
    assert h.hydration.summary()['total_ml']==1000
    assert h.celebration is not None and h.celebration.isVisible()
    assert h.celebration.geometry()==app.primaryScreen().geometry()
    QTest.mouseClick(h.celebration,Qt.MouseButton.LeftButton);app.processEvents()
    # Qt defers deletion; explicit drain for test.
    from PySide6.QtCore import QCoreApplication,QEvent
    QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete);assert h.celebration is None
    h.open_review(day());assert '1 L' in h.review_dialog.water_total_label.text()
    h.review_dialog.done(ReviewDialog.SNOOZE)
    h.settings.dnd=True;h.show_water_celebration(2000);assert h.celebration is None
    h.settings.dnd=False;h.settings.water_celebrations=False;h.show_water_celebration(2000);assert h.celebration is None
    h.settings.water_celebrations=True;h.show_water_celebration(2000)
    assert h.celebration is not None
    h.celebration.started-=5;h.celebration.tick();QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)
    assert h.celebration is None
    h.quit();app.processEvents()
print('PASS: review edit, snooze, water confirmation/idempotency, immediate overview, milestone overlay/DND/dismiss/timeout.')
