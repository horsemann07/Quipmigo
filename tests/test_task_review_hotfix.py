"""Regression coverage for active/completed separation and date-scoped reviews."""
import json
import os
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from desktop.core import Settings
from tasks.store import TaskStore, day
from tasks.reminders import ReviewStore, Scheduler, Reminder

class DailyReviewHotfix(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/'tasks.sqlite3';self.tasks=TaskStore(self.path)
        self.reviews=ReviewStore(self.tasks);self.today=day()
        self.old=(date.fromisoformat(self.today)-timedelta(days=1)).isoformat()
        self.cfg=Settings(water_enabled=False,movement_enabled=False,morning_enabled=False,evening_triggers=['time','lock'])
    def test_backlog_and_legacy_snapshot_are_excluded(self):
        selected=self.tasks.add('Priority');unselected=self.tasks.add('Backlog')
        done=self.tasks.add('Selected finished');self.tasks.save_plan([selected,done]);self.tasks.set_status(done,'done')
        self.reviews.request(self.today,'time')
        with self.tasks.connection() as db:
            db.execute('UPDATE reminder_reviews SET items_json=? WHERE review_date=?',(json.dumps([{'id':unselected,'planned':False}]),self.today))
        items=self.reviews.items(self.today)
        self.assertEqual({t['id'] for t in items},{selected,done})
        self.assertTrue(next(t for t in items if t['id']==done)['completed'])
        self.reviews.save(self.today,items,[selected,done])
        self.assertEqual(self.tasks.get(unselected)['status'],'todo')
        self.assertEqual(self.tasks.get(selected)['status'],'done')
    def test_no_repeat_after_save_skip_restart_and_old_queue(self):
        self.reviews.request(self.old,'lock');self.reviews.request(self.today,'time')
        self.reviews.save(self.today,[],[])
        reloaded=ReviewStore(TaskStore(self.path))
        reloaded.request(self.today,'lock');reloaded.request(self.today,'shutdown')
        for n in (0,600,1800):
            local=datetime.fromisoformat(self.today+'T20:00:00')+timedelta(seconds=n)
            state=reloaded.overview(self.today)
            self.assertTrue(state['review_saved']);self.assertIsNone(state['pending_review'])
            self.assertIsNone(Scheduler().tick(n,local,0,self.cfg,True,state['pending_review']))
            self.assertIsNone(Scheduler().tick(n,local,0,self.cfg,True,self.old))
        self.assertIsNotNone(reloaded.get(self.old)) # historical data retained
        tomorrow=(date.fromisoformat(self.today)+timedelta(days=1)).isoformat()
        reloaded.request(tomorrow,'time')
        self.assertEqual(reloaded.pending(tomorrow),tomorrow)
        reloaded.skip('evening',tomorrow);self.assertIsNone(reloaded.pending(tomorrow))
    def test_no_plan_is_empty_and_explicit_add_respects_limit(self):
        backlog=self.tasks.add('Unselected');self.reviews.request(self.today,'time')
        self.assertEqual(self.reviews.items(self.today),[])
        for n in range(3):
            task=self.tasks.add('New '+str(n));self.reviews.add_current_task(self.today,task)
        self.assertEqual(len(self.reviews.items(self.today)),3)
        with self.assertRaises(ValueError):self.reviews.add_current_task(self.today,backlog)
        self.assertEqual(self.tasks.get(backlog)['status'],'todo')
    def test_stale_plan_cannot_complete_unselected_tasks(self):
        a=self.tasks.add('First');b=self.tasks.add('Second')
        self.tasks.save_plan([a]);self.reviews.request(self.today,'time')
        items=self.reviews.items(self.today);self.tasks.save_plan([b])
        with self.assertRaises(ValueError):self.reviews.save(self.today,items,[a])
        self.assertEqual(self.tasks.get(a)['status'],'todo')
        self.assertEqual([t['id'] for t in self.reviews.items(self.today)],[b])

try:
    from PySide6.QtWidgets import QApplication
    from desktop.tasks_ui import TaskPage,ReviewDialog
    from PySide6.QtCore import Qt
except ImportError:
    QApplication=None

@unittest.skipUnless(QApplication is not None,'PySide6 not installed')
class TaskReviewWidgets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
        cls.app=QApplication.instance() or QApplication([])
    def test_complete_reopen_and_project_tab(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=TaskStore(Path(tmp)/'tasks.sqlite3')
            project=store.add_project('Sample');task=store.add('Work',project_id=project)
            host=SimpleNamespace(tasks=store,quick_task=lambda **kw:None,choose_plan=lambda **kw:None)
            page=TaskPage(host);self.assertEqual(page.table.rowCount(),1)
            page.table.selectRow(0);page.toggle_complete()
            self.assertEqual(page.table.rowCount(),0)
            page.tabs.setCurrentIndex(1);page.project.setCurrentIndex(page.project.findData(project))
            self.assertEqual(page.table.rowCount(),0)
            page.tabs.setCurrentIndex(2);self.assertEqual(page.table.rowCount(),1)
            page.table.selectRow(0);self.assertEqual(page.complete.text(),'Reopen task');page.toggle_complete()
            self.assertEqual(page.table.rowCount(),0);page.tabs.setCurrentIndex(0)
            self.assertEqual(page.table.rowCount(),1);self.assertEqual(store.get(task)['status'],'todo')
            page.deleteLater()
    def test_host_rejects_stale_automatic_followup_after_save(self):
        from desktop.host import Host
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as tmp:
            store=TaskStore(Path(tmp)/'tasks.sqlite3');r=ReviewStore(store);today=day()
            r.request(today,'time');r.save(today,[],[])
            host=SimpleNamespace(review_dialog=None,reviews=r,local_now=datetime.now)
            with unittest.mock.patch('desktop.host.ReviewDialog',new=Mock()) as dialog:
                Host.open_review(host,today,scheduled=True)
                Host.open_review(host,(date.today()-timedelta(days=1)).isoformat(),scheduled=True)
                dialog.assert_not_called()
    def test_evening_dialog_only_plan_and_empty_save(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=TaskStore(Path(tmp)/'tasks.sqlite3');r=ReviewStore(store);today=day()
            a=store.add('Selected');store.add('Unselected');store.save_plan([a]);r.request(today,'time')
            dialog=ReviewDialog(r,today);self.assertEqual(dialog.list.count(),1)
            self.assertEqual(dialog.list.item(0).data(Qt.ItemDataRole.UserRole),a)
            dialog.save();self.assertTrue(r.overview(today)['review_saved']);dialog.deleteLater()
        with tempfile.TemporaryDirectory() as tmp:
            store=TaskStore(Path(tmp)/'tasks.sqlite3');r=ReviewStore(store);store.add('Backlog');r.request(today,'time')
            dialog=ReviewDialog(r,today);self.assertEqual(dialog.list.count(),0)
            dialog.save();self.assertTrue(r.overview(today)['review_saved']);dialog.deleteLater()
