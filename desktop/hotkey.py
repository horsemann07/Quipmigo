"""Register a single OS hotkey; never install a keyboard hook or read typed keys."""
import sys, logging
from PySide6.QtCore import QAbstractNativeEventFilter, QTimer
from .core import DEFAULT_HOTKEY,hotkey_codes

class QuickHotkey(QAbstractNativeEventFilter):
    ID=0x444D
    def __init__(self,app,callback,enabled=True,chord=DEFAULT_HOTKEY):
        super().__init__();self.app=app;self.callback=callback;self.registered=False;self.chord=chord
        if enabled:self.enable()
    def enable(self):
        if self.registered or sys.platform!='win32':return self.registered
        import ctypes as c
        from ctypes import wintypes as w
        self.user=c.WinDLL('user32',use_last_error=True)
        self.user.RegisterHotKey.argtypes=[w.HWND,c.c_int,w.UINT,w.UINT];self.user.RegisterHotKey.restype=w.BOOL
        self.user.UnregisterHotKey.argtypes=[w.HWND,c.c_int];self.user.UnregisterHotKey.restype=w.BOOL
        # Register only the selected chord; never capture ordinary keystrokes.
        mods,key=hotkey_codes(self.chord)
        self.registered=bool(self.user.RegisterHotKey(None,self.ID,mods,key))
        if self.registered:self.app.installNativeEventFilter(self)
        else:logging.warning('Quick task hotkey unavailable; use tray menu')
        return self.registered
    def configure(self,chord,enabled):
        self.close();self.chord=chord
        return self.enable() if enabled else False
    def nativeEventFilter(self,eventType,message):
        if self.registered and bytes(eventType) in (b'windows_generic_MSG',b'windows_dispatcher_MSG'):
            import ctypes as c
            from ctypes import wintypes as w
            msg=w.MSG.from_address(int(message))
            if msg.message==0x0312 and msg.wParam==self.ID:
                QTimer.singleShot(0,self.callback);return True,0
        return False,0
    def close(self):
        if self.registered:
            self.user.UnregisterHotKey(None,self.ID);self.app.removeNativeEventFilter(self);self.registered=False
