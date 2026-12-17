from contextlib import closing
import sqlite3,tempfile,unittest
from pathlib import Path
from datetime import date
from tasks.store import TaskStore,day

class TaskStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.path=Path(self.temp.name)/'data'/'tasks.sqlite3';self.store=TaskStore(self.path)
    def tearDown(self):self.temp.cleanup()
    def test_create_reopen_database(self):
        i=self.store.add('  Review firmware  ','2026-12-18','high','in_progress')
        t=TaskStore(self.path).get(i);self.assertEqual((t['description'],t['due_date'],t['priority'],t['status']),('Review firmware','2026-12-18','high','in_progress'))
    def test_validation(self):
        for args in [('',),(' '*5,),('x'*501,),('x','2026-02-30'),('x','20261217'),('x',None,'urgent'),('x',None,'low','bad')]:
            with self.subTest(args=args),self.assertRaises(ValueError):self.store.add(*args)
        self.assertEqual(self.store.stats()['total'],0)
    def test_sort_priority_then_due(self):
        ids=[self.store.add('medium','2025-01-01'),self.store.add('late','2026-12-20','high'),self.store.add('none',None,'high'),self.store.add('early','2026-12-17','high'),self.store.add('low','2025-01-01','low')]
        self.assertEqual([t['id'] for t in self.store.list()],[ids[3],ids[1],ids[2],ids[0],ids[4]])
    def test_search_literal_and_safe(self):
        i=self.store.add("100% C++ ' SQL")
        self.store.add('100x unrelated')
        self.assertEqual([t['id'] for t in self.store.list('%')],[i]);self.assertEqual(self.store.list('c++')[0]['id'],i);self.assertEqual(self.store.list("' OR 1=1 --"),[])
    def test_filter(self):
        a=self.store.add('A',priority='high');b=self.store.add('B',priority='high',status='done');c=self.store.add('C',status='in_progress')
        self.assertEqual([t['id'] for t in self.store.list(status='pending',priority='high')],[a]);self.assertEqual([t['id'] for t in self.store.list(status='done')],[b]);self.assertEqual([t['id'] for t in self.store.list(status='in_progress')],[c])
    def test_update_and_completion(self):
        i=self.store.add('A');self.store.update(i,'B','2026-12-18','low','in_progress');self.assertEqual(self.store.get(i)['description'],'B');self.store.set_status(i,'done');stamp=self.store.get(i)['completed_at'];self.assertTrue(stamp);self.store.set_status(i,'done');self.assertEqual(self.store.get(i)['completed_at'],stamp);self.store.set_status(i,'todo');self.assertIsNone(self.store.get(i)['completed_at'])
    def test_add_completed(self):self.assertTrue(self.store.get(self.store.add('A',status='done'))['completed_at'])
    def test_archive_restore(self):
        i=self.store.add('A');self.store.archive(i);self.assertEqual(self.store.list(),[]);self.assertEqual(self.store.list(archived=True)[0]['id'],i)
        with self.assertRaises(ValueError):self.store.set_status(i,'done')
        self.store.archive(i,False);self.assertEqual(self.store.list()[0]['id'],i)
    def test_stats(self):
        self.store.add('late','2026-12-16');self.store.add('today','2026-12-17');self.store.add('done','2026-12-15',status='done');self.store.archive(self.store.add('archived','2026-12-14'))
        self.assertEqual(self.store.stats('2026-12-17'),dict(total=3,pending=2,done=1,overdue=1))
    def test_plan_save_rank_and_reopen(self):
        a=self.store.add('medium');b=self.store.add('high',priority='high');c=self.store.add('low',priority='low')
        p=self.store.save_plan([c,a,b],3,'2026-12-17');self.assertEqual([t['id'] for t in p['tasks']],[b,a,c]);self.assertEqual([t['rank'] for t in p['tasks']],[1,2,3]);self.assertEqual(TaskStore(self.path).plan('2026-12-17'),p)
    def test_plan_replace_not_duplicate(self):
        a=self.store.add('A');b=self.store.add('B');self.store.save_plan([a],3,'2026-12-17');p=self.store.save_plan([b],5,'2026-12-17');self.assertEqual(p['task_limit'],5);self.assertEqual([t['id'] for t in p['tasks']],[b])
    def test_plan_validation_atomic(self):
        ids=[self.store.add(str(i)) for i in range(6)];p=self.store.save_plan(ids[:3],3,'2026-12-17')
        for bad,lim in [(ids,5),([ids[0],ids[0]],3),([999],3),(ids[:1],4),([True],3)]:
            with self.subTest(bad=bad,lim=lim),self.assertRaises(ValueError):self.store.save_plan(bad,lim,'2026-12-17')
        self.assertEqual(self.store.plan('2026-12-17'),p)
    def test_carry_forward_and_completed_plan_members(self):
        a=self.store.add('A',priority='high');b=self.store.add('B');self.store.save_plan([a,b],3,'2026-12-17');self.store.set_status(a,'done');self.assertEqual([t['id'] for t in self.store.suggest(3)],[b]);self.assertEqual(self.store.plan('2026-12-17')['tasks'][0]['status'],'done');self.assertIsNone(self.store.plan('2026-12-18'))
        with self.assertRaises(ValueError):self.store.save_plan([a],3,'2026-12-18')
        self.store.save_plan([a,b],3,'2026-12-17')
    def test_archive_preserves_plan(self):
        a=self.store.add('A');self.store.save_plan([a],3,'2026-12-17');self.store.archive(a);self.assertEqual(self.store.plan('2026-12-17')['tasks'][0]['archived'],1);self.assertEqual(self.store.suggest(),[])
    def test_empty_plan_and_dates(self):
        self.assertIsNone(self.store.plan('2026-12-17'));self.assertEqual(self.store.save_plan([],5,'2026-12-17')['tasks'],[]);self.assertIsNotNone(self.store.plan('2026-12-17'));self.assertEqual(day(date(2026,12,17)),'2026-12-17')
    def test_schema_future_version_refused(self):
        with closing(sqlite3.connect(self.path)) as db:
            with db:db.execute('PRAGMA user_version=99')
        with self.assertRaises(RuntimeError):TaskStore(self.path)
        with closing(sqlite3.connect(self.path)) as db:self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],99)
