"""Data preservation, packaging contract and Windows identity regression tests."""
import ctypes
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from desktop.core import ROOT, VERSION, Settings, data_dir
from desktop.release import migrate_legacy_data, verify_runtime, db_health
from desktop.windows import INSTALL_MUTEX, installation_guard
from tasks.store import TaskStore
from tasks.hydration import HydrationStore
from tasks.reminders import ReviewStore
from tools.write_version_info import version_resource


class BrandAndInstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.old = self.base / 'DexMate'
        self.new = self.base / 'Quipmigo'

    def test_legacy_migration_preserves_projects_tasks_plans_reviews_settings(self):
        store = TaskStore(self.old / 'tasks.sqlite3')
        project = store.add_project('Personal')
        task = store.add('Synthetic private task', priority='high', project_id=project)
        store.save_plan([task], for_day='2026-12-19')
        ReviewStore(store).request('2026-12-19', 'shutdown')
        HydrationStore(store).record(250, '2026-12-19', 'receipt')
        Settings(theme='light', water_serving_ml=350).save(self.old / 'settings.json')
        (self.old / 'comedy-history.json').write_text('{"seen":[1,2,3]}', encoding='utf-8')
        (self.old / 'instance.lock').write_text('not copied', encoding='utf-8')
        (self.old / 'dexmate.log').write_text('not copied', encoding='utf-8')
        self.assertTrue(migrate_legacy_data(self.new))
        migrated = TaskStore(self.new / 'tasks.sqlite3')
        self.assertEqual(migrated.get(task)['description'], 'Synthetic private task')
        self.assertEqual(migrated.get(task)['project_id'], project)
        self.assertEqual(migrated.reminder_state('2026-12-19'), (True, '2026-12-19'))
        self.assertEqual(HydrationStore(migrated).summary('2026-12-19')['total_ml'], 250)
        self.assertEqual(Settings.load(self.new / 'settings.json').theme, 'light')
        self.assertEqual(Settings.load(self.new / 'settings.json').water_serving_ml, 350)
        self.assertEqual(json.loads((self.new / 'comedy-history.json').read_text()), {'seen':[1,2,3]})
        self.assertFalse((self.new / 'instance.lock').exists())
        self.assertFalse((self.new / 'dexmate.log').exists())
        self.assertEqual(db_health(self.old / 'tasks.sqlite3')['status'], 'ok')
        self.assertEqual(db_health(self.new / 'tasks.sqlite3')['status'], 'ok')
        migrated.set_status(task, 'done')
        self.assertEqual(store.get(task)['status'], 'todo')
        self.assertFalse(migrate_legacy_data(self.new))
        self.assertEqual(migrated.get(task)['status'], 'done')

    def test_existing_new_data_not_overwritten(self):
        old = TaskStore(self.old / 'tasks.sqlite3')
        old.add('Legacy task')
        new = TaskStore(self.new / 'tasks.sqlite3')
        ident = new.add('Already migrated')
        original = (self.new / 'tasks.sqlite3').read_bytes()
        self.assertFalse(migrate_legacy_data(self.new))
        self.assertEqual((self.new / 'tasks.sqlite3').read_bytes(), original)
        self.assertEqual(new.get(ident)['description'], 'Already migrated')

    def test_fresh_install_has_no_migration(self):
        self.assertFalse(migrate_legacy_data(self.new))
        self.assertFalse(self.new.exists())

    def test_corrupt_old_db_never_creates_empty_new_db(self):
        self.old.mkdir()
        (self.old / 'tasks.sqlite3').write_bytes(b'not a database')
        with self.assertRaises((OSError, RuntimeError, sqlite3.Error)):
            migrate_legacy_data(self.new)
        self.assertFalse(self.new.exists())
        self.assertEqual((self.old / 'tasks.sqlite3').read_bytes(), b'not a database')
        self.assertEqual(list(self.base.glob('.quipmigo-migration-*')), [])

    def test_legacy_wal_backup_includes_committed_data(self):
        store = TaskStore(self.old / 'tasks.sqlite3')
        db = sqlite3.connect(store.path)
        try:
            db.execute('PRAGMA journal_mode=WAL')
            ident = store.add('Committed task')
            self.assertTrue(migrate_legacy_data(self.new))
            self.assertEqual(TaskStore(self.new / 'tasks.sqlite3').get(ident)['description'], 'Committed task')
        finally:
            db.close()

    def test_data_dir_and_version(self):
        with patch('desktop.platforms.base.sys.platform','win32'), patch.dict('os.environ', {'LOCALAPPDATA': str(self.base)}):
            self.assertEqual(data_dir(), self.new)
        self.assertRegex(VERSION, r'^\d+\.\d+\.\d+$')
        self.assertTrue(verify_runtime(ROOT))
        s = version_resource(VERSION)
        self.assertIn('Quipmigo.exe', s)
        self.assertIn(f"StringStruct('ProductVersion', '{VERSION}')", s)

    def test_installer_has_stable_identity_and_separate_data(self):
        script = (ROOT / 'packaging/Quipmigo.iss').read_text()
        self.assertIn('AppId={{5D01C4EF-53E8-4DEB-B07C-37EE8CC6E500}', script)
        self.assertIn('AppMutex=' + INSTALL_MUTEX, script)
        self.assertIn('PrivilegesRequired=lowest', script)
        self.assertIn('DefaultDirName={localappdata}\\Programs\\Quipmigo', script)
        self.assertIn('UsePreviousAppDir=yes', script)
        self.assertIn('SetupIconFile=assets\\branding\\quipmigo.ico', script)
        self.assertNotIn('\n[UninstallDelete]', script)
        self.assertNotIn('\n[InstallDelete]', script)

    def test_named_mutex_lives_while_application_runs(self):
        fake = Mock()
        fake.CreateMutexW.return_value = 123
        with patch('desktop.windows.sys.platform', 'win32'), patch.object(ctypes, 'WinDLL', return_value=fake, create=True):
            with installation_guard():
                fake.CreateMutexW.assert_called_once_with(None, False, INSTALL_MUTEX)
                fake.CloseHandle.assert_not_called()
            fake.CloseHandle.assert_called_once_with(123)


if __name__ == '__main__':
    unittest.main()
