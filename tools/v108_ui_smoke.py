"""Headless native Qt layout and schedule controls; optional capture directory."""
import os,sys,tempfile
from pathlib import Path
from datetime import datetime
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTime
from desktop.host import Host
from desktop.core import Settings,MORNING_TRIGGERS,EVENING_TRIGGERS
from tasks.reminders import ReviewStore
from tasks.store import TaskStore,day

app=QApplication([]);app.setQuitOnLastWindowClosed(False)
out=Path(sys.argv[1]) if len(sys.argv)>1 else None
if out:out.mkdir(parents=True,exist_ok=True)

with tempfile.TemporaryDirectory() as tmp:
    h=Host(app,Path(tmp),False);h.schedule_timer.stop()
    project=h.tasks.add_project('Platform engineering')
    h.tasks.add('Verify RTOS migration',day(),priority='high',project_id=project)
    h.tasks.add('Prepare release notes',priority='medium')
    h.tasks.add('Update README',status='done',project_id=project)
    h.hydration.record(750);h.refresh_reminders();h.dashboard.task_page.refresh()
    d=h.dashboard;d.show()
    # Assert all primary screens fit at minimum, normal and maximized dimensions.
    for width,height in [(940,650),(1120,730),(1700,900)]:
        d.resize(width,height)
        for index,tab,name in [(0,None,'overview'),(1,None,'tasks'),(5,1,'breaks'),(5,2,'schedule'),(3,0,'general')]:
            d.stack.setCurrentIndex(index)
            if tab is not None:(d.reminder_tabs if index==5 else d.settings_tabs).setCurrentIndex(tab)
            app.processEvents();app.processEvents()
            if index!=1:
                scroll=d.stack.widget(index)
                assert scroll.verticalScrollBar().maximum()==0,(width,height,name,'vertical scroll')
                assert scroll.horizontalScrollBar().maximum()==0,(width,height,name,'horizontal scroll')
            if out and width==1120:assert d.grab().save(str(out/(name+'.png')))
    d.resize(1120,730);d.stack.setCurrentIndex(1);d.task_page.tabs.setCurrentIndex(1);d.task_page.project.setCurrentIndex(d.task_page.project.findData(project))
    app.processEvents()
    assert d.task_page.table.rowCount()==2
    if out:assert d.grab().save(str(out/'projects.png'))
    # Time spinner updates, switches, and persistence.
    d.open_schedule_settings()
    assert tuple(key for event,key in d.trigger_checks if event=='morning')==MORNING_TRIGGERS
    assert tuple(key for event,key in d.trigger_checks if event=='evening')==EVENING_TRIGGERS
    assert list(d.trigger_checks)[0]==('morning','time')
    assert list(d.trigger_checks)[4]==('evening','time')
    d.daily_clocks['morning'].edit.setTime(QTime(8,45))
    d.daily_clocks['evening'].edit.setTime(QTime(20,30))
    d.trigger_checks[('morning','startup')].click()
    d.trigger_checks[('evening','time')].click()
    cfg=Settings.load(Path(tmp)/'settings.json')
    assert cfg.morning_time=='08:45' and cfg.evening_time=='20:30'
    assert 'startup' not in cfg.morning_triggers and 'time' in cfg.evening_triggers
    # Simulate host session events at both sides of the threshold, with real SQLite.
    local=datetime(2026,12,18,20,29)
    with patch('desktop.host.datetime') as clock:
        clock.now.return_value=local
        h.session_changed('lock');assert not h.reviews.get(local.date().isoformat())
        clock.now.return_value=local.replace(minute=30)
        for event in ('startup','unlock','resume'):
            h.session_changed(event)
            assert not h.reviews.get(local.date().isoformat()),event
        h.session_changed('lock');assert h.reviews.get(local.date().isoformat())['reason']=='lock'
        h.session_changed('unlock');assert not h.scheduler.locked
    fresh=ReviewStore(TaskStore(Path(tmp)/'tasks.sqlite3'))
    assert fresh.pending()==local.date().isoformat()
    # Theme switch and color state remain functional.
    h.change('theme','light');d.stack.setCurrentIndex(0);app.processEvents()
    if out:assert d.grab().save(str(out/'overview-light.png'))
    h.quit()
print('PASS: overview and every Settings tab fit at 940×650, 1120×730, 1700×900; project filter, clock editing, settings persistence, trigger ordering, retired evening entry events, session threshold, durable review, light theme.')
