"""Persistent deferral and lock-intent workflow regression tests."""
import tempfile,unittest
from pathlib import Path
from datetime import datetime
from tasks.reminders import ReviewStore,Scheduler,Reminder
from tasks.store import TaskStore,day
from desktop.core import Settings

class ReviewDeferralTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'tasks.sqlite3'
        self.tasks=TaskStore(self.path);self.reviews=ReviewStore(self.tasks);self.date=day()
    def test_deferral_survives_restart_and_does_not_skip_or_complete(self):
        task=self.tasks.add('Keep pending')
        self.reviews.request(self.date,'time');self.reviews.defer(self.date)
        new=ReviewStore(TaskStore(self.path))
        self.assertIsNone(new.pending());self.assertEqual(new.overview(self.date)['deferred_review'],self.date)
        self.assertFalse(new.overview(self.date)['evening_skipped']);self.assertEqual(self.tasks.get(task)['status'],'todo')
        new.request(self.date,'time');self.assertIsNone(new.pending())
        self.assertEqual(new.release_deferred(),[self.date]);self.assertEqual(new.pending(),self.date)
    def test_deferred_saved_skipped_not_reopened(self):
        self.reviews.request(self.date,'time');self.reviews.defer(self.date)
        self.reviews.save(self.date,self.reviews.items(self.date),[])
        self.assertEqual(self.reviews.release_deferred(),[]);self.assertIsNone(self.reviews.pending())
        other='2026-12-01';self.reviews.request(other,'manual');self.reviews.defer(other)
        self.reviews.skip('evening',other)
        self.assertEqual(self.reviews.release_deferred(),[]);self.assertIsNone(self.reviews.pending())
    def test_snooze_preserves_pending_and_retries(self):
        s=Scheduler();cfg=Settings(water_enabled=False,movement_enabled=False,morning_enabled=False)
        local=datetime.now();self.reviews.request(self.date,'time')
        item=s.tick(1,local,0,cfg,False,self.reviews.pending());s.started(item);s.response('snooze',1,5)
        self.assertIsNone(s.tick(300,local,0,cfg,False,self.reviews.pending()))
        self.assertEqual(s.tick(301,local,0,cfg,False,self.reviews.pending()),Reminder('evening',self.date))

if __name__=='__main__':unittest.main()
