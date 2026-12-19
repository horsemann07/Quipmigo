"""Native Qt selection/lock workflow smoke; all Windows lock calls mocked."""
import os,sys,tempfile,time
from pathlib import Path
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication,QSystemTrayIcon
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from desktop.host import Host
from desktop.tasks_ui import ReviewDialog
from tasks.reminders import Reminder
from tasks.store import day

app=QApplication([]);app.setQuitOnLastWindowClosed(False)
out=Path(sys.argv[1]) if len(sys.argv)>1 else None
if out:out.mkdir(parents=True,exist_ok=True)
def capture(w,name):
    app.processEvents()
    if out:assert w.grab().save(str(out/(name+'.png')))

with tempfile.TemporaryDirectory() as tmp,patch.object(QSystemTrayIcon,'isSystemTrayAvailable',return_value=True):
    h=Host(app,Path(tmp),False);h.schedule_timer.stop();d=h.dashboard
    project=h.tasks.add_project('Platform');task=h.tasks.add('Verify RTOS migration',day(),priority='high',project_id=project)
    h.tasks.add('Prepare release notes',priority='medium')
    d.show();d.resize(1120,730);d.stack.setCurrentIndex(1);d.task_page.refresh();app.processEvents()
    t=d.task_page.table
    QTest.mouseClick(t.viewport(),Qt.MouseButton.LeftButton,pos=t.visualItemRect(t.item(0,0)).center())
    assert d.task_page.current_id()==task and d.task_page.edit.isEnabled()
    assert 'Selected: Verify RTOS migration' in d.task_page.result.text()
    d.task_page.refresh();assert d.task_page.current_id()==task
    capture(d,'tasks-selected')
    d.stack.setCurrentIndex(2);capture(d,'character')
    assert d.entrance.geometry().x()==d.humour.geometry().x()
    d.stack.setCurrentIndex(0);capture(d,'overview')
    assert d.nav_buttons[4].geometry().y()>d.nav_buttons[3].geometry().y()+100
    h.menu.show();capture(h.menu,'tray-menu');h.menu.hide()
    names=[a.text() for a in h.menu.actions() if a.isVisible() and not a.isSeparator()]
    assert 'Review && lock' in names and not any('Test' in a for a in names) and 'Stop performance' not in names
    # Explicit review-before-lock. No OS lock until an explicit decision.
    h.change('evening_time','00:00')
    with patch('desktop.host.lock_workstation',return_value=True) as lock:
        h.review_and_lock()
        assert h.review_dialog is not None and not lock.called
        capture(h.review_dialog,'review-and-lock')
        h.review_dialog.reject();assert not lock.called
        h.review_and_lock()
        h.review_dialog.done(ReviewDialog.NEXT_EXIT);lock.assert_called_once()
        assert h.reviews.pending() is None
        h.session_changed('lock') # same controlled lock, stays deferred
        assert h.reviews.pending() is None
        h.session_changed('unlock');h.session_changed('lock') # subsequent lock re-arms
        assert h.reviews.pending()==day()
        h.session_changed('unlock')
        h.review_and_lock();h.review_dialog.done(ReviewDialog.SNOOZE)
        assert lock.call_count==2 and h.reviews.pending()==day()
        assert h.scheduler.retry[Reminder('evening',day())]>time.monotonic()
        h.review_and_lock()
        assert lock.call_count==2
        h.review_dialog.save()
        assert lock.call_count==3 and h.reviews.pending() is None
    # Actual popup exposes manual actions with no countdown and fits its card.
    h.scheduled=Reminder('evening',day())
    h.popup.update_content({'mode':'talk','event':'evening','title':'Evening review','line':'Your backlog has its own backlog.','root':{'x':.5,'y':.65}},h.choose_screen().availableGeometry())
    app.processEvents();capture(h.popup,'evening-popup')
    assert h.popup.dismiss.text()=='Next lock/shutdown'
    assert h.popup.dismiss.geometry().right()<h.popup.row.width()
    h.popup.hide();h.scheduled=None
    # Verify elapsed timeout is ignored only for evening popups (native fallback).
    h.settings.response_timeout=1
    h.busy=True;h.payload={'event':'evening'};h.fallback=True;h.screen=h.choose_screen();h.area=h.screen.availableGeometry();h.talk_since=time.monotonic()-120
    with patch.object(h,'respond') as respond:
        h.poll();respond.assert_not_called()
        h.payload={'event':'water'};h.poll();respond.assert_called_once_with('dismiss')
    h.busy=False;h.popup.hide();h.quit();app.processEvents()
print('PASS: highlighted selected task, aligned character controls, compact tray, explicit review-before-lock, cancel/defer/snooze/save, same-lock suppression and evening timeout exemption.')
