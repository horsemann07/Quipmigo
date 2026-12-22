"""Real Qt offscreen smoke for navigation, synchronized reminders and task notes."""
import os,sys,tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication,QSystemTrayIcon,QDialog
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from desktop.host import Host
from desktop.tasks_ui import TaskDialog,PlanDialog,ReviewDialog
from tasks.store import day
app=QApplication([]);app.setQuitOnLastWindowClosed(False)
with tempfile.TemporaryDirectory() as tmp,patch.object(QSystemTrayIcon,'isSystemTrayAvailable',return_value=False):
    h=Host(app,Path(tmp),safe=True);h.schedule_timer.stop();d=h.dashboard;d.show();app.processEvents()
    assert d.stack.count()==7
    order=[b.text() for b in sorted(d.nav_buttons,key=lambda b:b.y())]
    assert [s.split('  ')[-1] for s in order]==['Overview','Reminders','Tasks','Character','Notes','Settings','Diagnostics']
    d.nav_buttons[5].click();assert d.stack.currentIndex()==5
    assert [d.reminder_tabs.tabText(i) for i in range(d.reminder_tabs.count())]==['Status','Break timers','Daily schedule']
    d.reminder_page_rows['water'].toggle.click()
    assert not h.settings.water_enabled
    assert d.reminder_rows['water'].toggle.text()==d.reminder_page_rows['water'].toggle.text()=='Resume'
    assert not d.reminder_checks['water_enabled'].isChecked()
    d.reminder_checks['water_enabled'].click()
    assert d.reminder_rows['water'].toggle.text()=='Pause'
    d.open_schedule_settings();assert d.stack.currentIndex()==5 and d.reminder_tabs.currentIndex()==2
    d.nav_buttons[2].click();assert d.character_choice.count()==1 and d.preview_event.isVisible()
    d.nav_buttons[6].click();assert d.stack.currentIndex()==6
    d.nav_buttons[3].click();assert d.settings_tabs.count()==1
    task=TaskDialog(h.tasks,parent=d);task.show();app.processEvents()
    assert not task.has_notes.isChecked() and task.notes_panel.isHidden()
    task.description.setText('Testing notes');task.has_notes.click();task.notes.setPlainText('**Acceptance**\n- Confirm actual log')
    task.notes_tabs.setCurrentIndex(1);app.processEvents()
    assert 'Acceptance' in task.notes_preview.toPlainText() and 'Confirm actual log' in task.notes_preview.toPlainText()
    task.save();tid=task.created_id;assert h.tasks.get(tid)['notes'].startswith('**Acceptance**')
    calls=[]
    def edit(dialog):
        calls.append(dialog.task['id']);assert dialog.has_notes.isChecked()
        dialog.notes.setPlainText('- Edited from review');dialog.save();return QDialog.DialogCode.Accepted
    h.choose_plan(for_day=day());plan=h.plan_dialog;app.processEvents()
    item=next(plan.items.item(i) for i in range(plan.items.count()) if plan.items.item(i).data(Qt.ItemDataRole.UserRole)==tid)
    with patch.object(TaskDialog,'exec',edit):
        plan.items.itemDoubleClicked.emit(item)
    assert calls==[tid] and h.tasks.get(tid)['notes']=='- Edited from review'
    plan.done(PlanDialog.SNOOZE)
    h.open_review(day());review=h.review_dialog;app.processEvents()
    item=next(review.list.item(i) for i in range(review.list.count()) if review.list.item(i).data(Qt.ItemDataRole.UserRole)==tid)
    with patch.object(TaskDialog,'exec',edit):review.list.itemDoubleClicked.emit(item)
    assert calls==[tid,tid]
    review.done(ReviewDialog.SNOOZE)
    # Check both light and dark layouts; scroll allowed on short displays.
    for theme in ('light','dark'):
        h.change('theme',theme)
        for size in [(940,650),(1120,730),(1700,900)]:
            d.resize(*size)
            for index in range(7):
                d.stack.setCurrentIndex(index);app.processEvents()
                widget=d.stack.widget(index)
                if hasattr(widget,'horizontalScrollBar'):assert widget.horizontalScrollBar().maximum()==0,(theme,size,index)
    h.quit();app.processEvents()
print('PASS: navigation, reminder sync, optional Markdown notes, review double-click, both themes and layout.')
