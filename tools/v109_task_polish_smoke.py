"""Exercise compact task workspace, deferred filters, badges and cream theme."""
import os,sys,tempfile
from pathlib import Path
from datetime import date,timedelta
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from desktop.host import Host,style
from tasks.store import day

app=QApplication([]);app.setQuitOnLastWindowClosed(False)
out=Path(sys.argv[1]) if len(sys.argv)>1 else None
if out:out.mkdir(exist_ok=True,parents=True)
def shot(w,n):
    app.processEvents();app.processEvents()
    if out:assert w.grab().save(str(out/(n+'.png')))
def due(n):return (date.today()+timedelta(days=n)).isoformat()

with tempfile.TemporaryDirectory() as tmp:
    h=Host(app,Path(tmp),False);h.schedule_timer.stop();d=h.dashboard
    a=h.tasks.add_project('Platform')
    b=h.tasks.add_project('Quipmigo')
    x=h.tasks.add('Verify RTOS migration',due(-1),priority='high',project_id=a)
    for name,days,priority,status,project in [
      ('Update signature UI',0,'high','in_progress',b),
      ('Review queue API compatibility',1,'medium','todo',a),
      ('Run integration regression suite',3,'high','in_progress',a),
      ('Prepare release notes',None,'medium','todo',b),
      ('Update project documentation',None,'low','done',b),
      ('Check build and test report',7,'low','todo',a),
      ('Organize backlog',None,'low','todo',None)]:
        h.tasks.add(name,due(days) if days is not None else None,priority,status,project_id=project)
    h.tasks.save_plan([x]);d.show();d.stack.setCurrentIndex(1)
    page=d.task_page
    for size in [(940,650),(1120,730),(1700,900)]:
        d.resize(*size);app.processEvents()
        assert d.size().width()==size[0],(d.size(),size)
        assert not page.filter_panel.isVisible()
        assert page.table.horizontalScrollBar().maximum()==0,(size,page.table.horizontalScrollBar().maximum())
        # Expand advanced controls and switch project view without horizontal overflow.
        page.filter_button.click();app.processEvents()
        assert page.filter_panel.isVisible()
        assert d.width()==size[0] and page.table.horizontalScrollBar().maximum()==0
        if size[0]==1120:shot(d,'filters')
        page.due_filter.setCurrentIndex(page.due_filter.findData('attention'))
        assert page.table.rowCount()==4
        assert '1' in page.filter_button.text()
        page.clear_filters.click();assert page.table.rowCount()==8
        page.filter_button.click()
        page.tabs.setCurrentIndex(1);page.project.setCurrentIndex(page.project.findData(a));app.processEvents()
        assert page.table.rowCount()==4 and page.table.isColumnHidden(1)
        assert d.width()==size[0]
        assert page.table.horizontalScrollBar().maximum()==0
        if size[0]==1120:shot(d,'projects')
        page.tabs.setCurrentIndex(0);app.processEvents()
    d.resize(1120,730);app.processEvents();t=page.table
    # Clicking a row and then refreshing or switching theme retains selection.
    QTest.mouseClick(t.viewport(),Qt.MouseButton.LeftButton,pos=t.visualItemRect(t.item(0,0)).center())
    assert page.current_id()==x
    assert 'Selected: Verify RTOS migration' in page.result.text()
    page.refresh();assert page.current_id()==x
    shot(d,'tasks-dark')
    h.change('theme','light');assert page.current_id()==x
    assert '#eae4d7' in d.styleSheet() and '#f5efe3' in d.styleSheet()
    shot(d,'tasks-cream')
    d.stack.setCurrentIndex(0);shot(d,'overview-cream')
    d.open_schedule_settings();shot(d,'schedule-cream')
    # Layout still fits in approved overview/settings at all tested resolutions.
    for size in [(940,650),(1120,730),(1700,900)]:
        d.resize(*size)
        for idx,tab in [(0,None),(5,1),(5,2),(3,0)]:
            d.stack.setCurrentIndex(idx)
            if tab is not None:(d.reminder_tabs if idx==5 else d.settings_tabs).setCurrentIndex(tab)
            app.processEvents();app.processEvents()
            w=d.stack.widget(idx)
            assert w.verticalScrollBar().maximum()==0,(size,idx,tab)
    h.change('theme','dark');d.stack.setCurrentIndex(1)
    page.focus_deadlines();assert page.filter_panel.isVisible() and page.table.rowCount()==4
    h.quit()
print('PASS: compact task toolbar at three resolutions, project filters, advanced filter state, selection persistence, cream theme and unchanged overview/settings layout.')
