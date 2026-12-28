"""macOS native services, intentionally no global input capture or screen recording."""
import logging
import math
from .base import Capabilities, Platform

log = logging.getLogger('quipmigo')

def idle_seconds():
    try:
        import Quartz
        value = float(Quartz.CGEventSourceSecondsSinceLastEventType(
            Quartz.kCGEventSourceStateCombinedSessionState, Quartz.kCGAnyInputEventType))
        return value if math.isfinite(value) and value >= 0 else None
    except Exception:
        return None

class MacSession:
    """Workspace notifications are best effort, not a guarantee of lock/shutdown."""
    def __init__(self, window, callback, enabled=True):
        self.callback = callback
        self.active = False
        self.registered = False
        self.tokens = []
        self.center = None
        self.asleep = False
        self.display_asleep = False
        self.session_inactive = False
        if not enabled:
            return
        try:
            import AppKit
            from Foundation import NSOperationQueue
            self.center = AppKit.NSWorkspace.sharedWorkspace().notificationCenter()
            self.active = True
            queue = NSOperationQueue.mainQueue()
            events = {
                'NSWorkspaceSessionDidResignActiveNotification': 'lock',
                'NSWorkspaceSessionDidBecomeActiveNotification': 'unlock',
                'NSWorkspaceWillSleepNotification': 'suspend',
                'NSWorkspaceDidWakeNotification': 'resume',
                'NSWorkspaceScreensDidSleepNotification': 'display_sleep',
                'NSWorkspaceScreensDidWakeNotification': 'display_wake',
                'NSWorkspaceWillPowerOffNotification': 'shutdown',
            }
            for name, action in events.items():
                token = self.center.addObserverForName_object_queue_usingBlock_(
                    getattr(AppKit, name), None, queue,
                    lambda notification, action=action: self.deliver(action))
                self.tokens.append(token)
            self.registered = True
        except Exception:
            log.exception('macOS session integration unavailable')
            self.close()

    @property
    def suspended(self):
        return self.asleep or self.display_asleep or self.session_inactive

    def deliver(self, action):
        if not self.active:
            return
        try:
            if action == 'lock':
                self.session_inactive = True
            elif action == 'unlock':
                self.session_inactive = False
            elif action == 'suspend':
                self.asleep = True
            elif action == 'resume':
                self.asleep = False
            elif action == 'display_sleep':
                self.display_asleep = True
                action = 'suspend'
            elif action == 'display_wake':
                self.display_asleep = False
                action = 'resume'
            self.callback(action)
        except Exception:
            log.exception('macOS session notification failed')

    def close(self):
        self.active = self.registered = False
        for token in self.tokens:
            try:
                self.center.removeObserver_(token)
            except Exception:
                log.exception('macOS notification cleanup failed')
        self.tokens.clear()

class MenuStatus:
    """Menu-bar status, no polling of system cursor or private window classes."""
    def __init__(self, tray, menu, parent=None, enabled=True):
        self.tray, self.menu = tray, menu
        self.actions = []
        if enabled:
            first = menu.actions()[0] if menu.actions() else None
            for title in ('Water', 'Walk / stretch', 'Morning', 'Evening'):
                from PySide6.QtGui import QAction
                action = QAction(title, menu)
                action.setEnabled(False)
                menu.insertAction(first, action)
                self.actions.append(action)
            self.actions.append(menu.insertSeparator(first))
    def update_rows(self, rows, theme, text):
        self.tray.setToolTip(text)
        for action, event, label in zip(self.actions, ('water','movement','morning','evening'),
                                       ('Water','Walk / stretch','Morning','Evening')):
            row = rows[event]
            action.setText(f"{label}: {row['next']} · {row['status']}")
    def set_style(self, style): pass
    def close(self):
        for action in self.actions:
            self.menu.removeAction(action)
            action.deleteLater()
        self.actions.clear()

class MacPlatform(Platform):
    # Global shortcuts, automatic system lock and full-screen detection are not
    # advertised in the beta. Login launch is managed manually in System Settings.
    capabilities = Capabilities('macOS', idle=True,
                                morning=('time','startup','unlock','resume'),
                                evening=('time','lock','shutdown'), menu_status=True)
    def idle_seconds(self): return idle_seconds()
    def session(self, *args, **kwargs): return MacSession(*args, **kwargs)
    def tray_hover(self, *args, **kwargs): return MenuStatus(*args, **kwargs)
