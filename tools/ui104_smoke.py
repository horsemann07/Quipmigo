"""Native Qt reminder-card smoke test; run with Quipmigo's virtual environment."""
import sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QEvent
from desktop.core import Settings,EVENTS
from desktop.polish import ReminderCard,TraySummary,TimeoutControl
from tasks.reminders import Scheduler
app=QApplication([])
host=SimpleNamespace(settings=Settings(),scheduler=Scheduler(),change=lambda *a:None,reset_timer=lambda *a:None)
rows={e:dict(status='Today’s planning skipped' if e=='morning' else 'Counting active time' if e in ('water','movement') else 'Waiting',next='30:00',last='Not shown yet') for e in ('water','movement','morning','evening')}
widgets=[]
for e,row in rows.items():
    w=ReminderCard(e,EVENTS[e],host);widgets.append(w);assert callable(w.event);w.update_row(row);w.show();app.sendEvent(w,QEvent(QEvent.Type.User))
tray=TraySummary();tray.update_rows(rows,'dark');tray.show();widgets.append(tray)
control=TimeoutControl(10);control.show();widgets.append(control);control.setValue(0);assert control.value()==0
app.processEvents()
for w in widgets:w.close()
print('Native reminder card smoke test passed')
