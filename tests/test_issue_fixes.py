import tempfile
import unittest
from pathlib import Path
from desktop.core import Settings
from tasks.hydration import HydrationStore
from tasks.reminders import ReviewStore, Reminder, Scheduler
from tasks.store import TaskStore, day

class IssueFixes(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'tasks.sqlite3';self.tasks=TaskStore(self.path)
        self.water=HydrationStore(self.tasks);self.reviews=ReviewStore(self.tasks)

    def test_milestone_once_per_day_after_undo_and_restart(self):
        for i in range(3):self.assertEqual(self.water.record_with_milestone(250,receipt=str(i)).milestone_ml,0)
        result=self.water.record_with_milestone(250,receipt='four')
        self.assertEqual((result.total_ml,result.milestone_ml),(1000,1000))
        self.assertFalse(self.water.record_with_milestone(250,receipt='four').inserted)
        self.water.undo_last()
        reloaded=HydrationStore(TaskStore(self.path))
        self.assertEqual(reloaded.record_with_milestone(250).milestone_ml,0)
        self.assertEqual(reloaded.record_with_milestone(1000).milestone_ml,2000)
        self.assertEqual(reloaded.record_with_milestone(1000,'2026-01-01').milestone_ml,1000)

    def test_multi_crossing_claims_both(self):
        self.assertEqual(self.water.record_with_milestone(2000).milestone_ml,2000)
        self.water.undo_last()
        self.assertEqual(self.water.record_with_milestone(1000).milestone_ml,0)

    def test_current_review_metadata_sync_and_saved_immutable(self):
        task=self.tasks.add('Old text',priority='low');self.tasks.save_plan([task])
        self.reviews.request(day(),'manual')
        self.tasks.update(task,'Updated text',priority='high')
        self.reviews.refresh_current_task(day(),task)
        row=self.reviews.items(day())[0]
        self.assertEqual((row['description'],row['priority']),('Updated text','high'))
        self.reviews.save(day(),self.reviews.items(day()),[])
        self.tasks.update(task,'Changed later')
        with self.assertRaises(ValueError):self.reviews.refresh_current_task(day(),task)
        self.assertEqual(self.reviews.items(day())[0]['description'],'Updated text')

    def test_settings_persist_and_validate(self):
        path=self.path.with_suffix('.json')
        Settings(water_celebrations=False).save(path)
        self.assertFalse(Settings.load(path).water_celebrations)
        path.write_text('{"water_celebrations":"false"}')
        self.assertTrue(Settings.load(path).water_celebrations)
