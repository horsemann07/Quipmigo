"""Optional notes are local, additive and preserve other task state."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from tasks.store import TaskStore, MAX_TASK_NOTES
from tasks.hydration import HydrationStore
from tasks.reminders import ReviewStore

class TaskNotesTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'tasks.sqlite3';self.store=TaskStore(self.path)
    def test_add_edit_search_and_clear(self):
        a=self.store.add('Fix bug',notes='**Acceptance**\n- Confirm legacy path')
        self.assertEqual(self.store.get(a)['notes'],'**Acceptance**\n- Confirm legacy path')
        self.assertEqual([t['id'] for t in self.store.list(search='legacy path')],[a])
        self.store.update(a,'New title')
        self.assertIn('Acceptance',self.store.get(a)['notes'])
        self.store.update(a,'New title',notes='')
        self.assertEqual(self.store.get(a)['notes'],'')
    def test_notes_are_optional_and_validation_atomic(self):
        a=self.store.add('Original')
        self.assertEqual(self.store.get(a)['notes'],'')
        for bad in (None,123,'x'*(MAX_TASK_NOTES+1)):
            with self.assertRaises(ValueError):self.store.update(a,'Changed',notes=bad)
        self.assertEqual(self.store.get(a)['description'],'Original')
    def test_existing_v3_database_migration_and_persistence(self):
        a=self.store.add('Existing task');self.store.save_plan([a]);water=HydrationStore(self.store);water.record(250)
        ReviewStore(self.store)
        with self.store.connection() as db:db.execute('DROP TABLE task_notes')
        reopened=TaskStore(self.path)
        self.assertEqual(reopened.get(a)['notes'],'')
        reopened.update(a,'Existing task',notes='- A\n- B')
        again=TaskStore(self.path)
        self.assertEqual(again.plan()['tasks'][0]['notes'],'- A\n- B')
        self.assertEqual(HydrationStore(again).summary()['total_ml'],250)
        with again.connection() as db:
            self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],3)
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
