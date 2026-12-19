"""Register one window-targeted OS hotkey; never capture typed keys."""
import sys
import logging
from PySide6.QtCore import QTimer
from .core import DEFAULT_HOTKEY, hotkey_codes


class QuickHotkey:
    ID = 0x444D

    def __init__(self, window, callback, enabled=True, chord=DEFAULT_HOTKEY):
        self.window = window
        self.callback = callback
        self.registered = False
        self.chord = chord
        self.hwnd = None
        self.user = None
        if enabled:
            self.enable()

    def enable(self):
        if self.registered or sys.platform != 'win32':
            return self.registered
        import ctypes as c
        from ctypes import wintypes as w
        try:
            self.hwnd = int(self.window.winId())
            self.user = c.WinDLL('user32', use_last_error=True)
            self.user.RegisterHotKey.argtypes = [w.HWND, c.c_int, w.UINT, w.UINT]
            self.user.RegisterHotKey.restype = w.BOOL
            self.user.UnregisterHotKey.argtypes = [w.HWND, c.c_int]
            self.user.UnregisterHotKey.restype = w.BOOL
            mods, key = hotkey_codes(self.chord)
            # Bind the shortcut to our own HWND, not a thread-only message.
            # This lets QWidget.nativeEvent receive WM_HOTKEY directly.
            self.registered = bool(self.user.RegisterHotKey(self.hwnd, self.ID, mods, key))
            if not self.registered:
                logging.warning('Quick task hotkey unavailable; use tray menu')
        except (OSError, AttributeError, RuntimeError, ValueError):
            logging.exception('Quick task hotkey registration failed; use tray menu')
            self.registered = False
        return self.registered

    def configure(self, chord, enabled):
        self.close()
        self.chord = chord
        return self.enable() if enabled else False

    def handle_message(self, msg):
        if self.registered and msg.hWnd == self.hwnd and msg.message == 0x0312 and msg.wParam == self.ID:
            # Recheck registration when the queued callback runs.
            QTimer.singleShot(0, self._activate)
            return True
        return False

    def _activate(self):
        if self.registered:
            self.callback()

    def close(self):
        if self.registered:
            self.registered = False
            try:
                self.user.UnregisterHotKey(self.hwnd, self.ID)
            except (OSError, AttributeError, RuntimeError):
                logging.exception('Quick task hotkey cleanup failed')
