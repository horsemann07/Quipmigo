"""Regression coverage for window-targeted native event dispatch and teardown."""
import ctypes
from ctypes import wintypes
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from desktop.hotkey import QuickHotkey
from desktop.session import SessionEvents
from desktop.native_events import dispatch_native_event


def msg(hwnd, number, wparam=0, lparam=0):
    m = wintypes.MSG()
    m.hWnd, m.message, m.wParam, m.lParam = hwnd, number, wparam, lparam
    return m


class TestNativeHotfix(unittest.TestCase):
    def setUp(self):
        self.window = Mock()
        self.window.winId.return_value = 1234

    def test_native_types_are_not_abstract_qt_filters(self):
        from PySide6.QtCore import QAbstractNativeEventFilter
        self.assertFalse(issubclass(QuickHotkey, QAbstractNativeEventFilter))
        self.assertFalse(issubclass(SessionEvents, QAbstractNativeEventFilter))

    def test_hotkey_registers_to_dashboard_hwnd(self):
        user = Mock()
        user.RegisterHotKey.return_value = 1
        with patch('desktop.hotkey.sys.platform', 'win32'), patch.object(ctypes, 'WinDLL', return_value=user, create=True):
            hotkey = QuickHotkey(self.window, Mock())
            self.assertTrue(hotkey.registered)
            self.assertEqual(user.RegisterHotKey.call_args.args[:2], (1234, QuickHotkey.ID))
            hotkey.close()
            user.UnregisterHotKey.assert_called_once_with(1234, QuickHotkey.ID)
            self.assertFalse(hotkey.registered)
            hotkey.close()
            self.assertEqual(user.UnregisterHotKey.call_count, 1)

    def test_registration_failure_does_not_crash(self):
        with patch('desktop.hotkey.sys.platform', 'win32'), patch.object(ctypes, 'WinDLL', side_effect=OSError('unavailable'), create=True):
            with self.assertLogs(level='ERROR'):
                hotkey = QuickHotkey(self.window, Mock())
            self.assertFalse(hotkey.registered)
            hotkey.close()

    def test_hotkey_routing_matches_only_own_hwnd_and_id(self):
        cb = Mock()
        h = QuickHotkey(self.window, cb, False)
        h.hwnd = 1234
        h.registered = True
        host = SimpleNamespace(hotkey=h, quitting=False)
        def dispatch(m):
            return dispatch_native_event(host, b'windows_generic_MSG', ctypes.addressof(m))
        with patch('desktop.hotkey.QTimer.singleShot', side_effect=lambda _, f: f()):
            self.assertEqual(dispatch(msg(999, 0x0312, h.ID)), (False, 0))
            self.assertEqual(dispatch(msg(1234, 0x0312, h.ID+1)), (False, 0))
            self.assertEqual(dispatch(msg(1234, 0x0312, h.ID)), (True, 0))
            cb.assert_called_once()

    def test_session_and_power_registration_and_dispatch(self):
        wts = Mock()
        wts.WTSRegisterSessionNotification.return_value = 1
        cb = Mock()
        with patch('desktop.session.sys.platform', 'win32'), patch.object(ctypes, 'WinDLL', return_value=wts, create=True):
            s = SessionEvents(self.window, cb)
        wts.WTSRegisterSessionNotification.assert_called_once_with(1234, 0)
        host = SimpleNamespace(session_events=s, quitting=False)
        def dispatch(m):
            self.assertEqual(dispatch_native_event(host, b'windows_generic_MSG', ctypes.addressof(m)), (False, 0))
        with patch('desktop.session.QTimer.singleShot', side_effect=lambda _, f: f()):
            dispatch(msg(888, 0x02B1, 7));cb.assert_not_called()
            dispatch(msg(1234, 0x02B1, 7))
            dispatch(msg(1234, 0x02B1, 8))
            dispatch(msg(1234, 0x0218, 0x12))
            dispatch(msg(1234, 0x0011, 0, 0x80000000))
            dispatch(msg(1234, 0x0016, 1, 0))
            dispatch(msg(1234, 0x0016, 0, 0)) # canceled shutdown
        self.assertEqual([c.args[0] for c in cb.call_args_list], ['lock','unlock','resume','logout','shutdown'])
        s.close()
        wts.WTSUnRegisterSessionNotification.assert_called_once_with(1234)
        dispatch(msg(1234, 0x0011));self.assertEqual(cb.call_count,5)

    def test_early_and_late_native_messages_pass_through(self):
        host=SimpleNamespace(quitting=False)
        m=msg(1234,0x0312, QuickHotkey.ID)
        self.assertEqual(dispatch_native_event(host,b'windows_generic_MSG',ctypes.addressof(m)),(False,0))
        self.assertEqual(dispatch_native_event(host,b'xcb_generic_event_t',0),(False,0))
        self.assertEqual(dispatch_native_event(host,b'windows_generic_MSG',0),(False,0))
        host.quitting=True
        host.hotkey=Mock()
        self.assertEqual(dispatch_native_event(host,b'windows_generic_MSG',ctypes.addressof(m)),(False,0))
        host.hotkey.handle_message.assert_not_called()

    def test_native_callback_error_is_contained_and_logged_once(self):
        host = SimpleNamespace(quitting=False, hotkey=Mock())
        host.hotkey.handle_message.side_effect=RuntimeError('test callback')
        m=msg(1234,0x0312,QuickHotkey.ID)
        with self.assertLogs('quipmigo', level='ERROR') as logged:
            for _ in range(2):
                self.assertEqual(dispatch_native_event(host,b'windows_generic_MSG',ctypes.addressof(m)),(False,0))
        self.assertEqual(len(logged.output),1)


if __name__=='__main__':
    unittest.main()
