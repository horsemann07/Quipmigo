import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
from datetime import datetime
from desktop.platforms import select
from desktop.platforms.base import data_directory, resource_root
from desktop.platforms.macos import MacSession, idle_seconds
from desktop.core import Settings
from tasks.reminders import Scheduler, Reminder

class PlatformTests(unittest.TestCase):
    def test_backend_contracts_and_capabilities(self):
        win, mac, other = (select(x) for x in ('win32','darwin','linux'))
        self.assertTrue(win.capabilities.hotkey)
        self.assertTrue(mac.capabilities.idle)
        self.assertFalse(mac.capabilities.lock)
        self.assertFalse(mac.capabilities.hotkey)
        self.assertFalse(other.capabilities.idle)
        self.assertIsNone(other.idle_seconds())
        self.assertEqual(mac.native_event(None, b'windows_generic_MSG', 1),(False,0))
        self.assertFalse(mac.hotkey(None,None).registered)

    def test_per_user_storage(self):
        import tempfile
        # Path uses the actual host's path flavour, even when the adapter
        # selection is synthetic. Use fully qualified paths on every OS.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            home = root / 'home'
            win_data = root / 'win'
            xdg_data = root / 'data'
            self.assertTrue(xdg_data.is_absolute())
            self.assertEqual(data_directory('win32', home, {'LOCALAPPDATA': str(win_data)}),
                             win_data / 'Quipmigo')
            self.assertEqual(data_directory('win32', home, {}),
                             home / 'AppData' / 'Local' / 'Quipmigo')
            self.assertEqual(data_directory('darwin', home, {'LOCALAPPDATA': str(win_data)}),
                             home / 'Library' / 'Application Support' / 'Quipmigo')
            self.assertEqual(data_directory('linux', home, {'XDG_DATA_HOME': str(xdg_data)}),
                             xdg_data / 'Quipmigo')
            for env in ({'XDG_DATA_HOME': 'relative'}, {'XDG_DATA_HOME': ''}, {}):
                with self.subTest(env=env):
                    self.assertEqual(data_directory('linux', home, env),
                                     home / '.local' / 'share' / 'Quipmigo')

    def test_windows_backend_delegation(self):
        win=select('win32')
        with patch('desktop.session.idle_seconds',return_value=12) as idle, patch('desktop.windows.lock_workstation',return_value=True) as lock:
            self.assertEqual(win.idle_seconds(),12)
            self.assertTrue(win.lock_workstation())
            idle.assert_called_once()
            lock.assert_called_once()

    def test_mac_idle_is_elapsed_only(self):
        quartz=SimpleNamespace(kCGEventSourceStateCombinedSessionState=0,kCGAnyInputEventType=0xffffffff,
                               CGEventSourceSecondsSinceLastEventType=Mock(return_value=12.5))
        with patch.dict(sys.modules,{'Quartz':quartz}):
            self.assertEqual(idle_seconds(),12.5)
            quartz.CGEventSourceSecondsSinceLastEventType.assert_called_once_with(0,0xffffffff)
            for value in (-1,float('nan'),float('inf'),None):
                quartz.CGEventSourceSecondsSinceLastEventType.return_value=value
                self.assertIsNone(idle_seconds())

    def test_no_fake_activity_on_error(self):
        with patch.dict(sys.modules,{'Quartz':None}):
            self.assertIsNone(idle_seconds())
            s=Scheduler(); cfg=Settings()
            self.assertIsNone(s.tick(0,datetime(2026,12,20,11),None,cfg,False))

    def test_idle_allows_active_reminder(self):
        cfg=Settings(morning_enabled=False,evening_enabled=False,water_minutes=1)
        scheduler=Scheduler()
        for t in range(0,60,5):
            self.assertIsNone(scheduler.tick(t,datetime(2026,12,20,11),1,cfg,True))
        self.assertEqual(scheduler.tick(60,datetime(2026,12,20,11),1,cfg,True),Reminder('water'))

    def test_notifications_and_cleanup(self):
        center=Mock()
        center.addObserverForName_object_queue_usingBlock_.side_effect=range(7)
        names=('SessionDidResignActive','SessionDidBecomeActive','WillSleep','DidWake','ScreensDidSleep','ScreensDidWake','WillPowerOff')
        appkit=SimpleNamespace(NSWorkspace=Mock(),**{'NSWorkspace'+n+'Notification':n for n in names})
        appkit.NSWorkspace.sharedWorkspace.return_value.notificationCenter.return_value=center
        foundation=SimpleNamespace(NSOperationQueue=Mock())
        callback=Mock()
        with patch.dict(sys.modules,{'AppKit':appkit,'Foundation':foundation}):
            s=MacSession(None,callback)
            self.assertTrue(s.registered)
            handlers={c.args[0]:c.args[3] for c in center.addObserverForName_object_queue_usingBlock_.call_args_list}
            handlers['WillSleep'](None); self.assertTrue(s.suspended)
            handlers['SessionDidResignActive'](None)
            handlers['DidWake'](None); self.assertTrue(s.suspended)
            handlers['SessionDidBecomeActive'](None); self.assertFalse(s.suspended)
            handlers['ScreensDidSleep'](None); self.assertTrue(s.suspended)
            handlers['ScreensDidWake'](None); self.assertFalse(s.suspended)
            handlers['WillPowerOff'](None)
            self.assertEqual([c.args[0] for c in callback.call_args_list],['suspend','lock','resume','unlock','suspend','resume','shutdown'])
            s.close();self.assertFalse(s.registered)
            self.assertEqual(center.removeObserver_.call_count,7)
            handlers['WillSleep'](None);self.assertEqual(callback.call_count,7)

    def test_safe_session_has_no_registration(self):
        s=MacSession(None,Mock(),enabled=False)
        self.assertFalse(s.registered)
        self.assertFalse(s.suspended)
        s.close()

    def test_frozen_resource_location(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            contents=Path(tmp)/'Quipmigo.app'/'Contents'
            (contents/'Resources').mkdir(parents=True)
            (contents/'MacOS').mkdir()
            (contents/'MacOS'/'Quipmigo').touch()
            with patch('desktop.platforms.base.sys.platform','darwin'), patch.object(sys,'frozen',True,create=True), patch.object(sys,'executable',str(contents/'MacOS'/'Quipmigo')):
                # Windows temporary paths can contain 8.3 aliases. Resolve
                # both sides and also verify they identify the same directory.
                actual = resource_root()
                expected = contents / 'Resources'
                self.assertEqual(actual.resolve(), expected.resolve())
                self.assertTrue(actual.samefile(expected))

    def test_ci_and_packaging_contract(self):
        root=resource_root()
        ci=(root/'.github/workflows/ci-cd.yml').read_text()
        spec=(root/'packaging/macos/Quipmigo.spec').read_text()
        build=(root/'scripts/build.sh').read_text()
        self.assertIn('needs: [release, macos]',ci)
        self.assertIn("startsWith(github.ref, 'refs/tags/v')",ci)
        self.assertIn('macos-15-intel',ci)
        self.assertIn('SHA256-macOS-$arch.txt',ci)
        self.assertIn('assets/runtime-integrity.json',spec)
        self.assertIn('assets/desktop_overlay.html',spec)
        self.assertIn('codesign --verify --deep --strict',build)
        self.assertIn('ditto -c -k',build)
        self.assertIn('--check',build)
