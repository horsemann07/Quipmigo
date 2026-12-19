"""Water logging and v3 additive database migration."""
import json
import tempfile
import unittest
from pathlib import Path
from datetime import date, timedelta
from desktop.core import Settings
from tasks.hydration import HydrationStore, liters, bottle_level
from tasks.reminders import ReviewStore
from tasks.store import TaskStore, day

class HydrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'tasks.sqlite3'
        self.tasks=TaskStore(self.path)
        self.water=HydrationStore(self.tasks)

    def test_log_daily_progress_and_rollover(self):
        today='2026-12-18'
        self.assertEqual(self.water.summary(today),{'total_ml':0,'entries':0})
        for i in range(1,6):
            self.water.record(250,today)
            self.assertEqual(self.water.summary(today),{'total_ml':250*i,'entries':i})
        self.assertEqual(self.water.summary('2026-12-19')['total_ml'],0)
        self.assertEqual(HydrationStore(TaskStore(self.path)).summary(today)['total_ml'],1250)

    def test_record_is_idempotent_and_serving_is_historical(self):
        self.assertTrue(self.water.record(250,'2026-12-18','reminder-one'))
        self.assertFalse(self.water.record(500,'2026-12-18','reminder-one'))
        self.water.record(400,'2026-12-18','reminder-two')
        self.assertEqual(self.water.summary('2026-12-18'),{'total_ml':650,'entries':2})
        self.assertTrue(self.water.undo_last('2026-12-18'))
        self.assertEqual(self.water.summary('2026-12-18'),{'total_ml':250,'entries':1})
        self.assertFalse(self.water.undo_last('2026-12-19'))

    def test_amount_validation(self):
        for amount in (0,-1,2001,True,'250',250.1):
            with self.subTest(amount=amount),self.assertRaises(ValueError):self.water.record(amount)
        self.assertEqual(self.water.summary()['total_ml'],0)

    def test_liter_and_bottle_scale(self):
        for ml,label,level in [(0,'0',0),(100,'0.1',.1),(250,'0.25',.25),(500,'0.5',.5),(750,'0.75',.75),(1000,'1',1),(1250,'1.25',.25),(2000,'2',1)]:
            self.assertEqual(liters(ml),label)
            self.assertAlmostEqual(bottle_level(ml),level)

    def test_previous_database_migration(self):
        project=self.tasks.add_project('Old project')
        task=self.tasks.add('Old task',day(),project_id=project)
        self.tasks.save_plan([task])
        reviews=ReviewStore(self.tasks);reviews.request(day(),'manual');reviews.skip('evening',day())
        self.tasks.mark_deadlines_shown(self.tasks.due_soon())
        with self.tasks.connection() as db:
            db.execute('DROP TABLE water_log');db.execute('PRAGMA user_version=2')
        migrated=TaskStore(self.path)
        self.assertEqual(migrated.get(task)['project_id'],project)
        self.assertEqual(migrated.plan()['tasks'][0]['id'],task)
        self.assertTrue(ReviewStore(migrated).overview(day())['evening_skipped'])
        self.assertEqual(migrated.due_soon(unseen=True),[])
        self.assertEqual(HydrationStore(migrated).summary()['total_ml'],0)
        with migrated.connection() as db:self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],3)

    def test_serving_settings_preserve_previous_preferences(self):
        path=Path(self.tmp.name)/'settings.json'
        path.write_text(json.dumps({'theme':'light','water_minutes':45}),encoding='utf-8')
        s=Settings.load(path);self.assertEqual(s.water_serving_ml,250);self.assertEqual(s.water_minutes,45);self.assertEqual(s.theme,'light')
        s.water_serving_ml=325;s.save(path)
        self.assertEqual(Settings.load(path).water_serving_ml,325)
        for value in (False,'250',0,2001):
            path.write_text(json.dumps({'water_serving_ml':value}),encoding='utf-8')
            self.assertEqual(Settings.load(path).water_serving_ml,250)
