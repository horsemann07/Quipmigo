import tempfile,unittest,json
from datetime import datetime,date,timedelta
from pathlib import Path
from desktop.core import Settings,ROOT
from tasks.store import TaskStore
from tasks.reminders import Scheduler, Reminder, ReviewStore

class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self.s=Scheduler();self.settings=Settings(morning_enabled=False,evening_enabled=False,water_minutes=1,movement_minutes=2);self.local=datetime(2026,12,17,10);self.t=0
    def tick(self,idle=0,blocked=False,plan=True,review=None,dt=5):
        self.t+=dt;self.local+=timedelta(seconds=dt)
        return self.s.tick(self.t,self.local,idle,self.settings,plan,review,blocked)
    def advance(self,seconds,**kw):
        out=None
        for _ in range(seconds//5):out=self.tick(**kw)
        return out
    def test_default_intervals(self):
        s=Settings();self.assertEqual((s.water_minutes,s.movement_minutes,s.snooze_minutes),(30,60,5))
    def test_water_due_done(self):
        self.tick();self.assertIsNone(self.advance(55));item=self.tick();self.assertEqual(item,Reminder('water'));self.s.started(item);self.s.response('done',self.t);self.assertEqual(self.s.water,0);self.assertIsNone(self.tick())
    def test_snooze_active_only(self):
        self.tick();item=self.advance(60);self.s.started(item);self.s.response('snooze',self.t,1);self.advance(60,idle=600);self.assertEqual(self.s.snoozes['water'],60);self.assertIsNone(self.advance(55));self.assertEqual(self.tick(),Reminder('water'))
    def test_movement_continuous_activity(self):
        self.settings.water_enabled=False;self.tick();self.assertIsNone(self.advance(115));self.assertEqual(self.tick(),Reminder('movement'));self.tick(idle=300);self.assertEqual(self.s.movement,0);self.assertIsNone(self.tick())
    def test_lock_pauses_water_resets_movement(self):
        self.tick();self.advance(30);self.s.session(True);self.advance(60);self.assertEqual(self.s.water,30);self.assertEqual(self.s.movement,0);self.s.session(False);self.assertIsNone(self.tick());self.assertEqual(self.advance(30),Reminder('water'))
    def test_sleep_gap_no_catchup(self):
        self.tick();self.advance(20);self.assertIsNone(self.tick(dt=3600));self.assertEqual(self.s.water,20);self.assertEqual(self.s.movement,0)
    def test_unknown_idle_suppresses(self):
        self.settings.morning_enabled=True;self.assertIsNone(self.tick(idle=None,plan=False));self.assertEqual(self.s.water,0)
    def test_dnd_defers_not_discards(self):
        self.tick();self.assertIsNone(self.advance(60,blocked=True));self.assertEqual(self.tick(),Reminder('water'))
    def test_first_login_plan_and_repeat(self):
        self.settings.morning_enabled=True;item=self.tick(plan=False);self.assertEqual(item,Reminder('morning','2026-12-17'));self.s.started(item);self.assertIsNone(self.tick(plan=False));self.s.response('done',self.t);self.assertIsNone(self.tick(plan=True));self.s.session(True);self.s.session(False);self.assertIsNone(self.tick(plan=True))
    def test_next_day_requires_new_session(self):
        self.settings.morning_enabled=True;self.settings.morning_time='00:00';self.tick(plan=True);self.local=datetime(2026,12,18,1);self.assertIsNone(self.tick(plan=False));self.s.session(True);self.s.session(False);self.assertEqual(self.tick(plan=False),Reminder('morning','2026-12-18'))
    def test_pending_review_priority(self):
        self.settings.morning_enabled=self.settings.evening_enabled=True;self.assertEqual(self.tick(plan=False,review='2026-12-17'),Reminder('evening','2026-12-17'))
    def test_review_rules(self):
        for h in (0,18,19,23):
            local=datetime(2026,12,17,h);self.assertEqual(self.s.should_review(local,'logout',Settings()),h>=19);self.assertEqual(self.s.should_review(local,'shutdown',Settings()),h>=19);self.assertEqual(self.s.should_review(local,'lock',Settings()),h>=19)
    def test_interrupt_retries(self):
        self.settings.morning_enabled=True;item=self.tick(plan=False);self.s.started(item);self.s.interrupted(self.t);self.assertIsNone(self.advance(55,plan=False));self.assertEqual(self.tick(plan=False),item)
    def test_no_fixed_7pm(self):
        self.settings.evening_enabled=True;self.local=datetime(2026,12,17,19);self.assertIsNone(self.tick())
    def test_settings_migration_validation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'settings.json';p.write_text('{"water_minutes":0,"movement_minutes":true,"snooze_minutes":100,"morning_enabled":"no"}', encoding='utf-8');s=Settings.load(p);self.assertEqual(s,Settings());s.water_minutes=45;s.save(p);self.assertEqual(Settings.load(p).water_minutes,45)
    def test_movement_bank(self):
        bank=json.loads((ROOT/'assets/movement_dialogues.json').read_text(encoding='utf-8'));self.assertEqual(len(bank),200);self.assertEqual(len({r['text'] for r in bank}),200);self.assertEqual({(r['language'],r['level']) for r in bank},{('en','friendly'),('en','savage'),('hi-Latn','friendly'),('hi-Latn','savage')});s=(ROOT/'assets/desktop_overlay.html').read_text(encoding='utf-8');self.assertIn("movement:'Movement break reminder'",s);self.assertIn("'evening','movement','entertainment'",s)

class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name)/'tasks.sqlite3';self.tasks=TaskStore(self.p);self.reviews=ReviewStore(self.tasks);self.today=date.today().isoformat()
    def tearDown(self):self.d.cleanup()
    def test_pending_reopen_and_duplicate(self):
        self.reviews.request(self.today,'shutdown');self.reviews.request(self.today,'logout');r=ReviewStore(TaskStore(self.p));self.assertEqual(r.pending(),self.today);self.assertEqual(r.get(self.today)['reason'],'shutdown')
    def test_save_atomic_carry_forward_and_snapshot(self):
        a=self.tasks.add('first',priority='high');b=self.tasks.add('second');self.tasks.save_plan([a,b]);self.reviews.request(self.today,'shutdown');items=self.reviews.items(self.today);self.reviews.save(self.today,items,[a]);self.assertIsNone(self.reviews.pending());self.assertEqual(self.tasks.get(a)['status'],'done');self.assertEqual([t['id'] for t in self.tasks.suggest()],[b]);self.tasks.update(b,'renamed');self.assertEqual(self.reviews.items(self.today)[1]['description'],'second');self.reviews.request(self.today,'logout');self.assertIsNone(self.reviews.pending())
    def test_unsaved_review_refreshes_later_changes(self):
        a=self.tasks.add('original');self.tasks.save_plan([a]);self.reviews.request(self.today,'shutdown');self.tasks.update(a,'updated');self.assertEqual(self.reviews.items(self.today)[0]['description'],'updated')
    def test_invalid_selection_does_not_save(self):
        a=self.tasks.add('first');self.tasks.save_plan([a]);self.reviews.request(self.today,'shutdown');items=self.reviews.items(self.today)
        with self.assertRaises(ValueError):self.reviews.save(self.today,items,[999]);
        self.assertEqual(self.reviews.pending(),self.today);self.assertEqual(self.tasks.get(a)['status'],'todo')
    def test_already_done_not_recompleted_if_reopened(self):
        a=self.tasks.add('done');self.tasks.save_plan([a]);self.tasks.set_status(a,'done');self.reviews.request(self.today,'shutdown');items=self.reviews.items(self.today);self.tasks.set_status(a,'todo');self.reviews.save(self.today,items,[a]);self.assertEqual(self.tasks.get(a)['status'],'todo')
    def test_empty_review(self):
        self.reviews.request(self.today,'shutdown');self.reviews.save(self.today,[],[]);self.assertIsNone(self.reviews.pending())
    def test_oldest_pending_first(self):
        yesterday=(date.today()-timedelta(days=1)).isoformat();self.reviews.request(self.today,'shutdown');self.reviews.request(yesterday,'logout');self.assertEqual(self.reviews.pending(),yesterday)

if __name__=='__main__':unittest.main()
