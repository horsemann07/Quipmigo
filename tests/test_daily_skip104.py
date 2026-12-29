import ast
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from desktop.core import ROOT, Settings
from desktop.reminder_status import overview, tray_text
from tasks.reminders import Reminder, ReviewStore, Scheduler
from tasks.store import TaskStore

class DailySkip104(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/'tasks.sqlite3'
        self.tasks=TaskStore(self.path); self.reviews=ReviewStore(self.tasks)
        self.date='2026-12-17'; self.local=datetime(2026,12,17,10)
        self.settings=Settings(water_enabled=False,movement_enabled=False)
    def tearDown(self):self.tmp.cleanup()
    def tick(self,s,t,local=None):
        local=local or self.local; db=self.reviews.overview(local.date().isoformat())
        return s.tick(t,local,0,self.settings,db['plan_saved'],db['pending_review'],morning_skipped=db['morning_skipped'])
    def test_morning_skip_survives_restart_and_unlock(self):
        task=self.tasks.add('Keep me pending'); s=Scheduler();item=self.tick(s,0)
        self.assertEqual(item,Reminder('morning',self.date))
        s.started(item);s.response('dismiss',0);self.reviews.skip(item.event,item.date)
        self.assertIsNone(self.tick(s,601));self.reviews=ReviewStore(TaskStore(self.path));s=Scheduler()
        self.assertIsNone(self.tick(s,0));s.session(True);s.session(False);self.assertIsNone(self.tick(s,5))
        self.assertFalse(self.reviews.overview(self.date)['plan_saved']);self.assertEqual(self.tasks.get(task)['status'],'todo')
        self.assertEqual(self.tasks.reminder_state(self.date),(True,None))
        self.assertEqual(self.tick(Scheduler(),0,self.local+timedelta(days=1)),Reminder('morning','2026-12-18'))
    def test_evening_skip_specific_date_not_requeued(self):
        task=self.tasks.add('Leave pending'); self.reviews.request(self.date,'shutdown')
        self.reviews.skip('evening',self.date);self.reviews.skip('evening',self.date)
        self.reviews=ReviewStore(TaskStore(self.path));self.reviews.request(self.date,'logout')
        self.assertIsNone(self.reviews.pending());self.assertIsNone(self.reviews.get(self.date)['saved_at'])
        self.assertEqual(self.tasks.get(task)['status'],'todo');self.assertTrue(self.reviews.overview(self.date)['evening_skipped'])
        self.reviews.request('2026-12-18','shutdown');self.assertEqual(self.reviews.pending(),'2026-12-18')
    def test_both_due_then_skip_each(self):
        self.reviews.request('2026-12-16','logout');self.reviews.request(self.date,'time');s=Scheduler();item=self.tick(s,0)
        self.assertEqual(item,Reminder('evening',self.date));self.reviews.skip(item.event,item.date)
        item=self.tick(s,5);self.assertEqual(item,Reminder('morning',self.date));self.reviews.skip(item.event,item.date)
        self.assertIsNone(self.tick(s,10));self.assertIsNone(self.tick(Scheduler(),0))
    def test_manual_save_after_skip(self):
        task=self.tasks.add('Actual work');self.reviews.skip('morning',self.date);self.tasks.save_plan([task],for_day=self.date)
        self.reviews.request(self.date,'manual');self.reviews.skip('evening',self.date);self.reviews.save(self.date,self.reviews.items(self.date),[])
        db=self.reviews.overview(self.date);rows=overview(Scheduler(),self.settings,self.local,0,db)
        self.assertTrue(db['plan_saved']);self.assertTrue(db['review_saved']);self.assertIn('saved',rows['morning']['status']);self.assertIn('saved',rows['evening']['status'])
        self.assertEqual(self.tasks.get(task)['status'],'todo')
    def test_skipped_dashboard_and_tray(self):
        for event in ('morning','evening'):self.reviews.skip(event,self.date)
        rows=overview(Scheduler(),self.settings,self.local,0,self.reviews.overview(self.date))
        self.assertIn('skipped',rows['morning']['status']);self.assertIn('skipped',rows['evening']['status']);self.assertIn('Morning: Skipped | Evening: Skipped',tray_text(rows))
    def test_snooze_is_not_skip(self):
        s=Scheduler();item=self.tick(s,0);s.started(item);s.response('snooze',0,5)
        self.assertFalse(self.reviews.overview(self.date)['morning_skipped']);self.assertIsNone(self.tick(s,299));self.assertEqual(self.tick(s,300),item)
    def test_invalid_skip_rejected(self):
        with self.assertRaises(ValueError):self.reviews.skip('water',self.date)
        with self.assertRaises(ValueError):self.reviews.skip('morning','bad')
    def test_qt_event_method_not_shadowed(self):
        tree=ast.parse((ROOT/'desktop/polish.py').read_text(encoding='utf-8'))
        card=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='ReminderCard')
        self.assertFalse(any(isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=='self' and n.attr=='event' and isinstance(n.ctx,ast.Store) for n in ast.walk(card)))
    def test_host_daily_paths(self):
        text=(ROOT/'desktop/host.py').read_text(encoding='utf-8')
        self.assertIn("if action=='dismiss':self.skip_daily(item)",text)
        self.assertIn("morning_skipped=db['morning_skipped']",text)
        self.assertIn("scheduled and not self.quitting and result==0:self.skip_daily(Reminder('morning',d.for_day))",text)
        self.assertIn("result==0 and not lock_after and not d.saved:self.skip_daily(item)",text)
