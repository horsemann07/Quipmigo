"""Windows session notifications and idle duration only, no input capture."""
import sys, logging
from PySide6.QtCore import QAbstractNativeEventFilter, QTimer

def idle_seconds():
    if sys.platform!='win32': return None
    import ctypes as c
    from ctypes import wintypes as w
    class Info(c.Structure):_fields_=[('cbSize',w.UINT),('dwTime',w.DWORD)]
    try:
        u=c.WinDLL('user32',use_last_error=True);k=c.WinDLL('kernel32');k.GetTickCount.restype=w.DWORD
        u.GetLastInputInfo.argtypes=[c.POINTER(Info)];u.GetLastInputInfo.restype=w.BOOL
        i=Info(c.sizeof(Info),0)
        return ((k.GetTickCount()-i.dwTime)&0xffffffff)/1000 if u.GetLastInputInfo(c.byref(i)) else None
    except (OSError,AttributeError):return None

class SessionEvents(QAbstractNativeEventFilter):
    def __init__(self,app,window,callback):
        super().__init__();self.app=app;self.callback=callback;self.registered=False;self.installed=False;self.hwnd=None
        if sys.platform!='win32':return
        import ctypes as c
        from ctypes import wintypes as w
        try:
            self.hwnd=int(window.winId());self.wts=c.WinDLL('wtsapi32',use_last_error=True)
            self.wts.WTSRegisterSessionNotification.argtypes=[w.HWND,w.DWORD];self.wts.WTSRegisterSessionNotification.restype=w.BOOL
            self.wts.WTSUnRegisterSessionNotification.argtypes=[w.HWND];self.wts.WTSUnRegisterSessionNotification.restype=w.BOOL
            self.registered=bool(self.wts.WTSRegisterSessionNotification(self.hwnd,0))
            app.installNativeEventFilter(self);self.installed=True
            if not self.registered:logging.warning('Session lock notifications unavailable')
        except (OSError,AttributeError):logging.exception('Session registration failed')
    def nativeEventFilter(self,eventType,message):
        if self.installed and bytes(eventType) in (b'windows_generic_MSG',b'windows_dispatcher_MSG'):
            import ctypes as c
            from ctypes import wintypes as w
            msg=w.MSG.from_address(int(message))
            if msg.message==0x02B1 and msg.hwnd==self.hwnd:
                action={5:'unlock',6:'logout',7:'lock',8:'unlock'}.get(msg.wParam)
                if action:
                    if action=='logout':self.callback(action)
                    else:QTimer.singleShot(0,lambda a=action:self.callback(a))
            elif msg.message==0x0011: # WM_QUERYENDSESSION; never delay or veto Windows.
                flags=int(msg.lParam)&0xffffffff
                if not flags&1:self.callback('logout' if flags&0x80000000 else 'shutdown')
            elif msg.message==0x0016 and msg.wParam: # WM_ENDSESSION
                flags=int(msg.lParam)&0xffffffff
                if not flags&1:self.callback('logout' if flags&0x80000000 else 'shutdown')
        return False,0
    def close(self):
        if self.registered:self.wts.WTSUnRegisterSessionNotification(self.hwnd);self.registered=False
        if self.installed:self.app.removeNativeEventFilter(self);self.installed=False
