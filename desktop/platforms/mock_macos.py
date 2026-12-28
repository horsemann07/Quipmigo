"""Synthetic macOS notifications and clock. Never calls native OS services."""
from datetime import datetime, timedelta
import time
from .macos import MacPlatform, MacSession


class SimulationClock:
    def __init__(self):
        self.offset = 0.0
        self.set_time(8, 0)

    def monotonic(self):
        return time.monotonic() + self.offset

    def set_time(self, hour, minute):
        self.anchor = datetime.now().replace(hour=hour, minute=minute, second=0, microsecond=0)
        self.anchor_tick = self.monotonic()

    def now(self):
        # Keep the task database and synthetic clock on the same local date.
        elapsed = max(0, self.monotonic() - self.anchor_tick)
        value = self.anchor + timedelta(seconds=min(elapsed, 86400))
        end = self.anchor.replace(hour=23, minute=59, second=59)
        return datetime.combine(datetime.now().date(), min(value, end).time())

    def advance(self, seconds):
        if not 0 <= seconds <= 5:
            raise ValueError('Advance in steps of at most five seconds')
        self.offset += seconds


class MockMacPlatform(MacPlatform):
    """Use the macOS capability contract and notification state machine only."""
    simulated = True

    def __init__(self):
        self.clock = SimulationClock()
        self.idle = 0.0

    def idle_seconds(self):
        return self.idle

    def session(self, window, callback, enabled=True):
        session = MacSession(window, callback, enabled=False)
        session.active = enabled
        # registered stays False: there is deliberately no native subscription.
        return session

    def emit(self, session, event):
        if event not in ('lock', 'unlock', 'suspend', 'resume', 'display_sleep', 'display_wake', 'shutdown'):
            raise ValueError('Unsupported simulated notification')
        session.deliver(event)
        if event == 'shutdown':
            session.deliver('suspend')
