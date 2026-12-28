"""Delegate to the existing and independently regression-tested Win32 code."""
from .base import Capabilities, Platform

class WindowsPlatform(Platform):
    capabilities = Capabilities('Windows', True, True, True, True, True,
                                ('time','startup','unlock','resume'),
                                ('time','lock','logout','shutdown'))
    def idle_seconds(self):
        from ..session import idle_seconds
        return idle_seconds()
    def fullscreen_active(self):
        from ..windows import fullscreen_active
        return fullscreen_active()
    def startup_enabled(self):
        from ..windows import startup_enabled
        return startup_enabled()
    def set_startup(self, enabled):
        from ..windows import set_startup
        return set_startup(enabled)
    def lock_workstation(self):
        from ..windows import lock_workstation
        return lock_workstation()
    def installation_guard(self):
        from ..windows import installation_guard
        return installation_guard()
    def set_app_identity(self):
        from ..windows import set_app_identity
        return set_app_identity()
    def hotkey(self, *args, **kwargs):
        from ..hotkey import QuickHotkey
        return QuickHotkey(*args, **kwargs)
    def session(self, *args, **kwargs):
        from ..session import SessionEvents
        return SessionEvents(*args, **kwargs)
    def native_event(self, *args):
        from ..native_events import dispatch_native_event
        return dispatch_native_event(*args)
    def tray_hover(self, *args, **kwargs):
        from ..tray_hover import TrayHover
        return TrayHover(*args, **kwargs)
