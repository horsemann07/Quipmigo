import tempfile,unittest
from pathlib import Path
from tasks.store import TaskStore,day
from tasks.reminders import ReviewStore
from desktop.core import ROOT

class UI103(unittest.TestCase):
 def test_add_to_empty_review_and_preserve_selection(self):
  with tempfile.TemporaryDirectory() as tmp:
   store=TaskStore(Path(tmp)/'tasks.sqlite3');r=ReviewStore(store);today=day();r.request(today,'manual');self.assertEqual(r.items(today),[])
   a=store.add('New task');b=store.add('Already completed');r.add_current_task(today,a);r.add_current_task(today,b);store.set_status(b,'done');r.add_current_task(today,a)
   items=r.items(today);self.assertEqual([t['id'] for t in items],[a,b]);self.assertTrue(items[1]['completed']);r.save(today,items,[a,b]);self.assertEqual(store.get(a)['status'],'done')
   with self.assertRaises(ValueError):r.add_current_task(today,store.add('Tomorrow task'))
 def test_historical_review_immutable(self):
  with tempfile.TemporaryDirectory() as tmp:
   store=TaskStore(Path(tmp)/'tasks.sqlite3');r=ReviewStore(store);r.request('2000-01-01','manual');a=store.add('new');before=r.items('2000-01-01')
   with self.assertRaises(ValueError):r.add_current_task('2000-01-01',a)
   self.assertEqual(r.items('2000-01-01'),before)
 def test_new_assets_and_packaging(self):
  for name in ('up-dark','up-light','down-dark','down-light'):
   self.assertTrue((ROOT/'assets/ui'/f'{name}.png').read_bytes().startswith(b'\x89PNG'))
  self.assertIn('assets\\ui;assets/ui',(ROOT/'scripts/build.cmd').read_text(encoding='utf-8'))
