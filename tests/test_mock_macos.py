"""Platform-neutral checks for synthetic macOS events and time progression."""
import unittest
from unittest.mock import Mock, patch
from datetime import datetime
from desktop.platforms.mock_macos import MockMacPlatform, SimulationClock
from desktop.platforms.macos import MacPlatform
from desktop.core import Settings
from tasks.reminders import Reminder, Scheduler


class MockMacTests(unittest.TestCase):
    def test_capabilities_and_no_native_actions(self):
        adapter = MockMacPlatform()
        self.assertEqual(adapter.capabilities, MacPlatform.capabilities)
        with patch.dict('sys.modules', {'AppKit': None, 'Quartz': None, 'Foundation': None}):
            session = adapter.session(None, Mock())
            self.assertTrue(session.active)
            self.assertFalse(session.registered)
            self.assertFalse(adapter.hotkey(None, None).registered)
            self.assertFalse(adapter.lock_workstation())
            self.assertFalse(adapter.startup_enabled())
            self.assertEqual(adapter.native_event(None, '', 0), (False, 0))
            with self.assertRaises(OSError):
                adapter.set_startup(True)
            session.close()

    def test_session_events(self):
        adapter = MockMacPlatform()
        callback = Mock()
        session = adapter.session(None, callback)
        for event, suspended in [('lock', True), ('suspend', True), ('resume', True),
                                 ('unlock', False), ('display_sleep', True), ('display_wake', False),
                                 ('shutdown', True)]:
            adapter.emit(session, event)
            self.assertEqual(session.suspended, suspended)
        self.assertEqual([c.args[0] for c in callback.call_args_list],
                         ['lock','suspend','resume','unlock','suspend','resume','shutdown','suspend'])
        with self.assertRaises(ValueError):
            adapter.emit(session, 'logout')
        session.close()

    @patch('desktop.platforms.mock_macos.time.monotonic', return_value=1024.125)
    def test_clock_progress_and_date(self, _monotonic):
        clock = SimulationClock()
        clock.set_time(10, 0)
        before = clock.monotonic()
        for _ in range(12):
            clock.advance(5)
        self.assertEqual(clock.monotonic() - before, 60)
        self.assertEqual(clock.now().strftime('%H:%M'), '10:01')
        self.assertEqual(clock.now().date(), datetime.now().date())
        clock.set_time(23, 59)
        for _ in range(24):
            clock.advance(5)
        self.assertEqual(clock.now().strftime('%H:%M'), '23:59')
        with self.assertRaises(ValueError):
            clock.advance(60)

    @patch('desktop.platforms.mock_macos.time.monotonic', return_value=1024.125)
    def test_active_time_scheduler(self, _monotonic):
        adapter = MockMacPlatform()
        scheduler = Scheduler()
        cfg = Settings(morning_enabled=False, evening_enabled=False, water_minutes=1)
        scheduler.tick(adapter.clock.monotonic(), adapter.clock.now(), adapter.idle_seconds(), cfg, False)
        for _ in range(12):
            adapter.clock.advance(5)
            item = scheduler.tick(adapter.clock.monotonic(), adapter.clock.now(), adapter.idle_seconds(), cfg, False)
        self.assertEqual(item, Reminder('water'))
        scheduler.started(item)
        scheduler.response('done', adapter.clock.monotonic())
        adapter.idle = 600
        adapter.clock.advance(5)
        self.assertIsNone(scheduler.tick(adapter.clock.monotonic(), adapter.clock.now(), adapter.idle_seconds(), cfg, False))
        self.assertEqual(scheduler.water, 0)

    def test_evening_requires_selected_event(self):
        adapter = MockMacPlatform()
        cfg = Settings(evening_time='19:00', evening_triggers=['lock'])
        adapter.clock.set_time(18, 59)
        self.assertFalse(Scheduler.should_review(adapter.clock.now(), 'lock', cfg))
        adapter.clock.set_time(19, 0)
        self.assertTrue(Scheduler.should_review(adapter.clock.now(), 'lock', cfg))
        self.assertFalse(Scheduler.should_review(adapter.clock.now(), 'unlock', cfg))
        self.assertIsNone(Scheduler().evening_active_reason(adapter.clock.now(), cfg))


    def test_cli_uses_disposable_data_and_bypasses_windows_guard(self):
        from pathlib import Path
        import main
        from desktop import platforms
        captured = []
        def fake_run(args, removed, folder):
            path = Path(folder)
            self.assertTrue(path.is_dir())
            self.assertTrue(args.mock_macos)
            self.assertTrue(platforms.platform_api.simulated)
            (path / 'synthetic.txt').write_text('test')
            captured.append(path)
            return 0
        with patch.object(platforms, 'platform_api', platforms.platform_api), \
             patch('sys.argv', ['main.py', '--mock-macos', '--show']), \
             patch.object(main, 'verify_runtime', return_value=True), \
             patch.object(main, 'secure_environment', return_value=[]), \
             patch.object(main, 'installation_guard', side_effect=AssertionError('native guard')), \
             patch.object(main, 'data_dir', side_effect=AssertionError('real data')), \
             patch.object(main, 'run_desktop', side_effect=fake_run):
            self.assertEqual(main.main(), 0)
        self.assertFalse(captured[0].exists())


if __name__ == '__main__':
    unittest.main()
