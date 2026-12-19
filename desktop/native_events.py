"""Dispatch window-targeted Win32 messages without Qt native event filters."""
from ctypes import wintypes
import logging

log = logging.getLogger('quipmigo')
WINDOWS_MESSAGES = (b'windows_generic_MSG', b'windows_dispatcher_MSG')


def dispatch_native_event(host, event_type, message):
    """Called by the dashboard's non-abstract QWidget.nativeEvent.

    Never swallow session/power messages; Qt and Windows must handle them
    normally. Only the explicitly registered hotkey can be consumed.
    """
    try:
        if bytes(event_type) not in WINDOWS_MESSAGES or getattr(host, 'quitting', False) or getattr(host, 'safe', False):
            return False, 0
        address = int(message)
        if not address:
            return False, 0
        msg = wintypes.MSG.from_address(address)
        if msg.message == 0x0312:  # WM_HOTKEY
            hotkey = getattr(host, 'hotkey', None)
            if hotkey is not None and hotkey.handle_message(msg):
                return True, 0
        elif msg.message in (0x02B1, 0x0218, 0x0011, 0x0016):
            session = getattr(host, 'session_events', None)
            if session is not None:
                session.handle_message(msg)
    except Exception:
        # A native callback must not propagate a Python exception into Qt's
        # event loop. Log once to avoid flooding on an unexpected ABI error.
        if not getattr(host, '_native_dispatch_error_logged', False):
            host._native_dispatch_error_logged = True
            log.exception('Windows message dispatch failed; continuing without handling this event')
    return False, 0
