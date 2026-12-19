import unittest,tempfile,json
from datetime import datetime,timedelta
from pathlib import Path
from desktop.core import Settings,DEFAULT_HOTKEY,hotkey_codes,hotkey_parts,response_expired,ROOT
from desktop.reminder_status import overview,tray_text,duration
from desktop.recovery import recovery_reason
from tasks.reminders import Scheduler,Reminder,ReviewStore
from tasks.store import TaskStore

class Controls(unittest.TestCase):
    def test_timeout_all_values_and_migration(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'settings.json'
            for seconds in range(31):
                Settings(response_timeout=seconds).save(p)
                self.assertEqual(Settings.load(p).response_timeout,seconds)
            for value,expected in [(45,30),(180,30),(-1,10),(True,10),('0',10)]:
                p.write_text(json.dumps({'response_timeout':value}),encoding='utf-8');self.assertEqual(Settings.load(p).response_timeout,expected)
    def test_timeout_off_and_exact_boundary(self):
        self.assertFalse(response_expired(9999,0,0))
        self.assertFalse(response_expired(99,None,1))
        for seconds in range(1,31):
            self.assertFalse(response_expired(10+seconds-.001,10,seconds));self.assertTrue(response_expired(10+seconds,10,seconds))
        self.assertTrue(recovery_reason(9,0,0,'talk',0,'1'))
    def test_hotkey_codes(self):
        self.assertEqual(hotkey_codes(DEFAULT_HOTKEY),(0x4003,0x54));self.assertEqual(hotkey_codes('Ctrl+Shift+T'),(0x4006,0x54));self.assertEqual(hotkey_codes('Ctrl+Alt+Shift+F12'),(0x4007,0x7b))
        for bad in ('Ctrl+T','Win+T','Ctrl+Alt','Ctrl+Alt+Delete',None,[],'Ctrl+Alt+t'):
            with self.assertRaises(ValueError):hotkey_parts(bad)
    def test_hotkey_settings_persist(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'settings.json';Settings(hotkey_chord='Ctrl+Shift+F9',quick_hotkey=False).save(p);self.assertEqual(Settings.load(p).hotkey_chord,'Ctrl+Shift+F9');self.assertFalse(Settings.load(p).quick_hotkey)
            p.write_text('{"hotkey_chord":[]}',encoding='utf-8');self.assertEqual(Settings.load(p).hotkey_chord,DEFAULT_HOTKEY)
    def test_host_uses_timeout_guard_both_paths(self):
        s=(ROOT/'desktop/host.py').read_text(encoding='utf-8');self.assertIn('setRange(0,30)',(ROOT/'desktop/polish.py').read_text(encoding='utf-8'));self.assertEqual(s.count("if self.payload.get('event')!='evening' and response_expired("),2);self.assertIn('self.hotkey.configure(',s);self.assertIn('self.tray.setToolTip(tray_text(rows))',s)

class CountdownTests(unittest.TestCase):
    def setUp(self):
        self.s=Scheduler();self.settings=Settings(water_minutes=1,movement_minutes=2);self.local=datetime(2026,12,17,10);self.t=0;self.db=dict(plan_saved=True,review_saved=False,pending_review=None,last={})
    def tick(self,dt=5,idle=0,blocked=False):
        self.t+=dt;self.local+=timedelta(seconds=dt);return self.s.tick(self.t,self.local,idle,self.settings,self.db['plan_saved'],self.db['pending_review'],blocked)
    def rows(self,idle=0,blocked=False):return overview(self.s,self.settings,self.local,idle,self.db,blocked,self.t)
    def test_countdown_real_active_time(self):
        self.tick();self.tick();self.assertEqual(self.rows()['water']['next'],'00:55');self.assertEqual(self.rows()['movement']['next'],'01:55')
    def test_pause_resume_independent(self):
        self.tick();self.tick();self.settings.water_enabled=False;self.tick();self.assertEqual(self.s.water,5);self.assertEqual(self.s.movement,10);self.assertEqual(self.rows()['water']['status'],'Paused by you');self.settings.water_enabled=True;self.tick();self.assertEqual(self.s.water,10)
    def test_snooze_freezes_when_disabled(self):
        self.tick();self.s.started(Reminder('water'));self.s.response('snooze',self.t,1);self.settings.water_enabled=False;self.tick();self.assertEqual(self.s.remaining('water',self.settings),60);self.settings.water_enabled=True;self.tick();self.assertEqual(self.s.remaining('water',self.settings),55);self.assertEqual(self.rows()['water']['status'],'Snoozed')
    def test_reset_clears_snooze_and_retry_only_for_target(self):
        self.tick();self.tick();self.s.snoozes['water']=5;self.s.retry[Reminder('water')]=100;self.s.reset_timer('water');self.assertEqual(self.s.remaining('water',self.settings),60);self.assertNotIn('water',self.s.snoozes);self.assertNotIn(Reminder('water'),self.s.retry);self.assertEqual(self.s.movement,5)
        with self.assertRaises(ValueError):self.s.reset_timer('morning')
    def test_idle_and_lock(self):
        self.tick();self.tick();self.tick(idle=300);self.assertEqual(self.rows(idle=300)['water']['next'],'00:55');self.assertEqual(self.rows(idle=300)['movement']['next'],'02:00');self.assertIn('Paused',self.rows(idle=300)['water']['status']);self.s.session(True);self.assertIn('Paused',self.rows()['water']['status'])
    def test_due_and_showing(self):
        self.tick();self.s.water=60;self.assertEqual(self.rows(blocked=True)['water']['status'],'Due — waiting for availability');self.s.started(Reminder('water'));self.assertEqual(self.rows()['water']['status'],'Reminder showing');self.assertIn('Showing',tray_text(self.rows()))
    def test_daily_status(self):
        self.tick();self.assertEqual(self.rows()['morning']['status'],'Today’s plan saved');self.db['plan_saved']=False;self.assertEqual(self.rows()['morning']['status'],'Today’s plan pending');self.db['pending_review']='2026-12-16';self.assertIn('2026-12-16',self.rows()['evening']['status']);self.db['pending_review']=None;self.db['review_saved']=True;self.assertEqual(self.rows()['evening']['status'],'Today’s review saved');self.settings.evening_enabled=False;self.assertEqual(self.rows()['evening']['status'],'Paused by you')
    def test_format_and_tooltip(self):
        self.assertEqual(duration(1.1),'00:02');self.assertEqual(duration(-1),'00:00');self.assertEqual(duration(14400),'240:00');self.assertLessEqual(len(tray_text(self.rows())),127)
    def test_durable_last_shown_and_daily_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'tasks.sqlite3';store=TaskStore(p);r=ReviewStore(store);date=self.local.date().isoformat();self.assertEqual(r.overview(date)['last'],{});r.record_shown('water');store.save_plan([],for_day=date);r.request(date,'shutdown');r=ReviewStore(TaskStore(p));state=r.overview(date);self.assertTrue(state['plan_saved']);self.assertEqual(state['pending_review'],date);self.assertIn('water',state['last']);self.assertNotEqual(overview(self.s,self.settings,self.local,0,state)['water']['last'],'Not shown yet');r.save(date,[],[]);self.assertTrue(r.overview(date)['review_saved']);self.assertIsNone(r.overview(date)['pending_review'])
            with self.assertRaises(ValueError):r.record_shown('entertainment')
