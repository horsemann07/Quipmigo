"""Configured local-time and session eligibility, no Windows dependency."""
import json,tempfile,unittest
from datetime import datetime,timedelta
from pathlib import Path
from desktop.core import Settings,valid_clock,MORNING_TRIGGERS,EVENING_TRIGGERS
from tasks.reminders import Scheduler,Reminder,ReviewStore
from tasks.store import TaskStore

class DailySchedule(unittest.TestCase):
    def setUp(self):
        self.s=Scheduler()
        self.cfg=Settings(water_enabled=False,movement_enabled=False)
        self.start=datetime(2026,12,18,9)
        self.s.observe_session(self.start)
    def test_defaults_and_legacy_settings(self):
        self.assertEqual((self.cfg.morning_time,self.cfg.evening_time),('10:00','19:00'))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'settings.json';p.write_text('{"water_minutes":45}')
            cfg=Settings.load(p)
            self.assertEqual(cfg.water_minutes,45)
            self.assertEqual(cfg.morning_triggers,['startup','unlock','resume'])
            self.assertEqual(cfg.evening_triggers,['lock','logout','shutdown'])
    def test_times_and_triggers_persist(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'settings.json'
            cfg=Settings(morning_time='08:45',evening_time='21:30',morning_triggers=['unlock'],evening_triggers=['time','shutdown'])
            cfg.save(p)
            self.assertEqual(Settings.load(p),cfg)
    def test_trigger_order_and_legacy_evening_migration(self):
        self.assertEqual(MORNING_TRIGGERS,('time','startup','unlock','resume'))
        self.assertEqual(EVENING_TRIGGERS,('time','lock','logout','shutdown'))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'settings.json'
            p.write_text(json.dumps(dict(morning_triggers=['unlock','time','startup'],
                evening_triggers=['startup','logout','unlock','time','resume','logout'],
                morning_time='08:30',evening_time='20:15',water_minutes=45)))
            cfg=Settings.load(p)
            self.assertEqual(cfg.morning_triggers,['time','startup','unlock'])
            self.assertEqual(cfg.evening_triggers,['time','logout'])
            self.assertEqual((cfg.morning_time,cfg.evening_time,cfg.water_minutes),('08:30','20:15',45))
            cfg.save(p);self.assertEqual(Settings.load(p),cfg)
            # Do not silently enable extra events when a removed option was
            # the only selection, or when the user had disabled all triggers.
            p.write_text(json.dumps(dict(evening_triggers=['startup','unlock','resume'])))
            self.assertEqual(Settings.load(p).evening_triggers,[])
    def test_invalid_values_are_safe(self):
        for value in ('25:00','10:60','1:30','12:30:00',None,True):
            self.assertFalse(valid_clock(value))
        self.assertTrue(valid_clock('00:00'));self.assertTrue(valid_clock('23:59'))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'settings.json'
            p.write_text(json.dumps(dict(morning_time='25:00',evening_time=False,morning_triggers=['lock'],evening_triggers={'time':True})))
            self.assertEqual(Settings.load(p),Settings())
            p.write_text(json.dumps(dict(morning_triggers=['startup','startup'],evening_triggers=[])))
            self.assertEqual(Settings.load(p).morning_triggers,['startup'])
            self.assertEqual(Settings.load(p).evening_triggers,[])
    def test_morning_early_start_arms_and_waits(self):
        self.assertTrue(self.s.morning_armed(self.start,self.cfg))
        self.assertFalse(self.s.morning_due(self.start,self.cfg))
        later=self.start+timedelta(hours=1)
        self.assertTrue(self.s.morning_due(later,self.cfg))
        self.assertEqual(self.s.tick(10,later,0,self.cfg,False),Reminder('morning','2026-12-18'))
    def test_morning_late_start(self):
        local=self.start.replace(hour=11);s=Scheduler();s.observe_session(local)
        self.assertTrue(s.morning_due(local,self.cfg))
    def test_unlock_only_ignores_startup_and_waits(self):
        self.cfg.morning_triggers=['unlock'];later=self.start.replace(hour=12)
        self.assertFalse(self.s.morning_due(later,self.cfg))
        self.s.session(False,self.start)
        self.assertTrue(self.s.morning_due(later,self.cfg))
        self.assertFalse(self.s.morning_due(later+timedelta(days=1),self.cfg))
    def test_resume_only_arms_without_unlock(self):
        self.cfg.morning_triggers=['resume'];later=self.start.replace(hour=12)
        self.assertFalse(self.s.morning_due(later,self.cfg))
        self.s.resumed(self.start)
        self.assertTrue(self.s.morning_due(later,self.cfg))
        self.s.session(True,later)
        self.assertIsNone(self.s.tick(20,later,0,self.cfg,False))
    def test_time_only_every_date_and_dnd(self):
        self.cfg.morning_triggers=['time'];later=self.start.replace(hour=10)+timedelta(days=1)
        self.assertIsNone(self.s.tick(1,later,0,self.cfg,False,blocked=True))
        self.assertEqual(self.s.tick(2,later,0,self.cfg,False),Reminder('morning','2026-12-19'))
        self.assertIsNone(self.s.tick(3,later,0,self.cfg,True))
        self.assertIsNone(self.s.tick(4,later,0,self.cfg,False,morning_skipped=True))
    def test_evening_time_only(self):
        self.cfg.evening_time='20:30';self.cfg.evening_triggers=['time']
        self.assertIsNone(self.s.evening_active_reason(self.start.replace(hour=20,minute=29),self.cfg))
        self.assertEqual(self.s.evening_active_reason(self.start.replace(hour=20,minute=30),self.cfg),'time')
        self.assertFalse(self.s.should_review(self.start.replace(hour=21),'lock',self.cfg))
    def test_evening_event_respects_selected_threshold(self):
        self.cfg.evening_time='18:45'
        for event in ('lock','logout','shutdown'):
            self.assertFalse(self.s.should_review(self.start.replace(hour=18,minute=44),event,self.cfg))
            self.assertTrue(self.s.should_review(self.start.replace(hour=18,minute=45),event,self.cfg))
        self.cfg.evening_triggers=['lock']
        self.assertFalse(self.s.should_review(self.start.replace(hour=19),'shutdown',self.cfg))
    def test_retired_evening_events_never_qualify(self):
        # Protect the runtime even if a caller constructs Settings directly
        # instead of using the migration in Settings.load().
        self.cfg.evening_triggers=['startup','unlock','resume'];end=self.start.replace(hour=19)
        for event in ('startup','unlock','resume'):
            self.assertFalse(self.s.should_review(end,event,self.cfg))
        self.s.session(False,end);self.s.resumed(end)
        self.assertIsNone(self.s.evening_active_reason(end,self.cfg))
        s=Scheduler();s.observe_session(end)
        self.assertIsNone(s.evening_active_reason(end,self.cfg))
        # Explicit active-time selection is still allowed, independently of
        # any session-entry event.
        self.cfg.evening_triggers.append('time')
        self.assertEqual(s.evening_active_reason(end,self.cfg),'time')
        self.assertFalse(s.should_review(end,'unlock',self.cfg))
    def test_no_trigger_or_disabled(self):
        self.cfg.morning_triggers=[];self.cfg.evening_triggers=[]
        end=self.start.replace(hour=22)
        self.assertFalse(self.s.morning_due(end,self.cfg));self.assertIsNone(self.s.evening_active_reason(end,self.cfg))
        self.cfg.evening_triggers=['time','lock'];self.cfg.evening_enabled=False
        self.assertIsNone(self.s.evening_active_reason(end,self.cfg));self.assertFalse(self.s.should_review(end,'lock',self.cfg))
    def test_saved_and_skipped_review_not_reopened(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'tasks.db';r=ReviewStore(TaskStore(p))
            r.request('2026-12-18','lock');r.request('2026-12-18','shutdown')
            self.assertEqual(r.pending(),'2026-12-18');self.assertEqual(r.get('2026-12-18')['reason'],'lock')
            r.save('2026-12-18',[],[]);r.request('2026-12-18','unlock')
            self.assertIsNone(ReviewStore(TaskStore(p)).pending())
            r.request('2026-12-19','shutdown');r.skip('evening','2026-12-19');r.request('2026-12-19','logout')
            self.assertIsNone(ReviewStore(TaskStore(p)).pending())

if __name__=='__main__':unittest.main()
