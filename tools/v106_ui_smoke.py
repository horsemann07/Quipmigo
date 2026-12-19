"""Optional UI and deadline flow smoke test, using synthetic tasks and temporary storage.
Run with QT_QPA_PLATFORM=offscreen for headless capture. Optional first argument
is a directory for real native Qt screenshots (not Windows acceptance evidence).
"""
import os
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QDate, QRect
from desktop.host import Host, style
from desktop.polish import DueCalendar
from desktop.tasks_ui import TaskDialog, PlanDialog
from tasks.reminders import Reminder

app=QApplication([])
app.setQuitOnLastWindowClosed(False)
out=Path(sys.argv[1]) if len(sys.argv)>1 else None
if out:out.mkdir(parents=True,exist_ok=True)

def capture(widget,name):
    widget.show();app.processEvents()
    if out:assert widget.grab().save(str(out/(name+'.png')))

def d(offset=0):
    return (date.today()+timedelta(days=offset)).isoformat()

with tempfile.TemporaryDirectory() as root:
    h=Host(app,Path(root),False)
    h.schedule_timer.stop()
    p=h.tasks.add_project('Quipmigo');q=h.tasks.add_project('RideCast')
    h.tasks.add('Validate STM32 UART connection',d(-1),'high',project_id=q)
    h.tasks.add('Verify Windows build',d(),'high',project_id=p)
    h.tasks.add('Test character animation',d(1),'medium',project_id=p)
    h.tasks.add('Prepare meeting notes',project_id=q)
    h.tasks.add('Update README',status='done',project_id=p)
    h.tasks.add('Buy new notebook')
    h.dashboard.stack.setCurrentIndex(1)
    h.dashboard.resize(1100,850)
    h.dashboard.task_page.refresh()
    capture(h.dashboard,'all-tasks')
    page=h.dashboard.task_page
    page.tabs.setCurrentIndex(1);page.project.setCurrentIndex(page.project.findData(p))
    assert page.table.rowCount()==3
    capture(h.dashboard,'project-tasks')
    editor=TaskDialog(h.tasks,project_id=p);editor.setStyleSheet(style('dark'))
    capture(editor,'quick-task')
    cal=DueCalendar(dark=True);cal.setStyleSheet(style('dark'));cal.setSelectedDate(QDate.currentDate().addDays(2));cal.resize(430,340)
    capture(cal,'calendar')
    plan=PlanDialog(h.tasks);plan.setStyleSheet(style('dark'))
    assert plan.deadline_items.count()==3
    capture(plan,'morning-planner')
    for widget in (editor,cal,plan):widget.hide()
    h.screen=app.primaryScreen();h.area=h.screen.availableGeometry()
    for event,title in [('water','Water reminder'),('movement','Walking reminder'),('morning','Morning task planning'),('evening','Evening task review')]:
        h.deadline_rows=h.tasks.due_soon() if event=='morning' else []
        h.deadline_day=d()
        h.payload=h.settings.request(event)
        h.main_joke=h.comedy.pick(event)
        h.popup.update_content({'mode':'talk','event':event,'title':title,'line':h.main_joke['text'],'root':{'x':.5,'y':.65}},h.area)
        capture(h.popup,event+'-popup')
        assert h.popup.line.text()==h.main_joke['text']
        h.popup.hide()
    # Simulate a scheduled native fallback, then dismissal. Morning marks
    # only actual scheduled presentation; preview hasn't consumed any notice.
    assert len(h.tasks.due_soon(unseen=True))==3
    h.scheduled=Reminder('morning',d());h.scheduler.started(h.scheduled)
    h.payload=h.settings.request('morning');h.main_joke=h.comedy.pick('morning')
    h.deadline_rows=h.tasks.due_soon();h.deadline_day=d();h.busy=True;h.shown_recorded=False
    h.native_fallback('Smoke test fallback')
    assert h.popup.line.text()==h.main_joke['text']
    assert h.tasks.due_soon(unseen=True)==[]
    h.respond('dismiss')
    assert h.reviews.overview(d())['morning_skipped']
    # A deadline added later is eligible despite morning already dismissed.
    new=h.tasks.add('New urgent task',d(2),project_id=p)
    assert [t['id'] for t in h.tasks.due_soon(unseen=True)]==[new]
    with patch('desktop.host.idle_seconds',return_value=0),patch('desktop.host.fullscreen_active',return_value=False):
        h.schedule_tick()
    assert h.payload['event']=='deadline' and h.busy
    capture(h.popup,'deadline-popup')
    assert h.tasks.due_soon(unseen=True)==[]
    h.respond('done')
    assert page.tabs.currentIndex()==0 and page.table.rowCount()==4
    print('Native UI: both task tabs, project quick entry, calendar, morning deadlines, consistent fallback joke, deadline alert, dedup and filtered task navigation passed.')
    h.quit()
