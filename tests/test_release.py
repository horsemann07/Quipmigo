import hashlib,json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from datetime import datetime
from desktop.core import ROOT,Settings
from desktop.release import (ASSET,MANIFEST,verify_runtime,local_renderer_allowed,db_health,backup_database,diagnostics,secure_environment)
from tasks.store import TaskStore
from tasks.reminders import ReviewStore,Scheduler,Reminder

class ReleaseTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
 def tearDown(self):self.tmp.cleanup()
 def test_release_integrity(self):self.assertTrue(verify_runtime(ROOT))
 def test_modified_renderer_rejected(self):
  p=self.root/ASSET;p.parent.mkdir();p.write_bytes(b'original');(self.root/MANIFEST).write_text(json.dumps(dict(file=ASSET,bytes=8,sha256=hashlib.sha256(b'original').hexdigest())), encoding='utf-8')
  self.assertTrue(verify_runtime(self.root));p.write_bytes(b'tampered');self.assertFalse(verify_runtime(self.root))
 def test_bad_manifest(self):
  p=self.root/MANIFEST;p.parent.mkdir();p.write_text('[]', encoding='utf-8');self.assertFalse(verify_runtime(self.root));p.write_text('x'*5000, encoding='utf-8');self.assertFalse(verify_runtime(self.root))
 def test_file_allowlist(self):
  p=self.root/'overlay.html';self.assertTrue(local_renderer_allowed(p,p));self.assertFalse(local_renderer_allowed(p,self.root/'settings.json'));self.assertFalse(local_renderer_allowed(p,p,local=False));self.assertFalse(local_renderer_allowed(p,p,query='secret'));self.assertFalse(local_renderer_allowed(p,p,host='remote'))
 def test_env_overrides(self):
  with patch.dict(os.environ,{'QTWEBENGINE_DISABLE_SANDBOX':'1','QTWEBENGINE_CHROMIUM_FLAGS':'--no-sandbox','QTWEBENGINE_REMOTE_DEBUGGING':'9222','QTWEBENGINEPROCESS_PATH':'untrusted','QUIPMIGO_TEST':'keep'},clear=True):
   self.assertEqual(len(secure_environment()),4);self.assertEqual(dict(os.environ),{'QUIPMIGO_TEST':'keep'})
 def test_backup_and_reopen(self):
  p=self.root/'tasks.sqlite3';t=TaskStore(p);r=ReviewStore(t);a=t.add('private task',priority='high');t.save_plan([a]);r.request(datetime.now().date().isoformat(),'shutdown');b=self.root/'backup.sqlite3';backup_database(p,b);self.assertEqual(db_health(b)['status'],'ok');copy=TaskStore(b);self.assertEqual(copy.get(a)['description'],'private task');self.assertIsNotNone(ReviewStore(copy).pending());t.set_status(a,'done');self.assertEqual(copy.get(a)['status'],'todo')
  with self.assertRaises(FileExistsError):backup_database(p,b)
  with self.assertRaises(ValueError):backup_database(p,p)
 def test_readonly_health_missing_corrupt(self):
  p=self.root/'absent.sqlite3';self.assertEqual(db_health(p)['status'],'not_created');self.assertFalse(p.exists());p.write_bytes(b'broken');self.assertEqual(db_health(p)['status'],'unavailable')
 def test_diagnostics_excludes_private_data(self):
  p=self.root/'tasks.sqlite3';TaskStore(p).add('UNIQUE_PRIVATE_DESCRIPTION');s=json.dumps(diagnostics(ROOT,self.root));self.assertNotIn('UNIQUE_PRIVATE_DESCRIPTION',s);self.assertNotIn(str(self.root),s)
 def test_reminder_state_single_read(self):
  t=TaskStore(self.root/'db');r=ReviewStore(t);day='2026-12-17';self.assertEqual(t.reminder_state(day),(False,None));i=t.add('test');t.save_plan([i],for_day=day);r.request(day,'shutdown');self.assertEqual(t.reminder_state(day),(True,day));self.assertEqual(t.reminder_state(day,False,False),(True,None));self.assertEqual(t.reminder_state(day,True,False),(True,None))
 def test_bounded_settings(self):
  p=self.root/'settings.json';p.write_text(' '*70000, encoding='utf-8');self.assertEqual(Settings.load(p),Settings())
 def test_expired_retries_removed(self):
  s=Scheduler();s.retry={Reminder('water'):10,Reminder('morning','2026-12-16'):1000};s.tick(20,datetime(2026,12,17,10),0,Settings(),True);self.assertEqual(s.retry,{})
 def test_runtime_csp(self):
  s=(ROOT/ASSET).read_text(encoding='utf-8');self.assertIn('Content-Security-Policy',s);self.assertIn("connect-src 'none'",s);self.assertNotIn("'unsafe-eval'",s);self.assertIn("script-src 'sha256-",s)
