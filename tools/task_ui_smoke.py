r"""Optional Qt UI smoke test: temporary DB, no tray, no real task data.
Run from project root: .venv\Scripts\python.exe tools/task_ui_smoke.py
"""
import sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication,QDialog
from desktop.tasks_ui import TaskDialog,PlanDialog,TaskPage
from tasks.store import TaskStore

class Host:
    def __init__(self,store):self.tasks=store
    def quick_task(self,*args,**kwargs):pass
    def choose_plan(self,*args,**kwargs):pass

app=QApplication([])
with tempfile.TemporaryDirectory() as root:
    store=TaskStore(Path(root)/'tasks.sqlite3')
    d=TaskDialog(store);d.description.setText('Test first task');d.priority.setCurrentIndex(d.priority.findData('high'));d.save();assert d.result()==QDialog.DialogCode.Accepted
    store.add('Second task');store.add('Third task');store.add('Fourth task');store.add('Fifth task')
    p=PlanDialog(store);assert len(p.selected())==3;p.limit.setCurrentIndex(p.limit.findData(5));p.suggest();assert len(p.selected())==5;p.save();assert p.result()==QDialog.DialogCode.Accepted
    page=TaskPage(Host(store));assert page.table.rowCount()==5;page.search.setText('first');assert page.table.rowCount()==1;page.table.selectRow(0);page.toggle_complete();assert store.list('first')[0]['status']=='done'
    page.search.clear();page.today_only.setChecked(True);assert page.table.rowCount()==5
    page.close();p.close();d.close()
print('Qt task UI smoke test passed (temporary database).')
