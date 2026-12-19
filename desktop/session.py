"""Windows session notifications and idle duration only, no input capture."""
import sys, logging
from PySide6.QtCore import QTimer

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

class SessionEvents:
    """Native window session/power notifications delivered by QWidget.nativeEvent."""
    def __init__(self,window,callback,enabled=True):
        self.callback=callback
        self.registered=False
        self.active=False
        self.hwnd=None
        self.wts=None
        if not enabled or sys.platform!='win32':return
        import ctypes as c
        from ctypes import wintypes as w
        try:
            self.hwnd=int(window.winId())
            self.active=True # Power/end-session events are independent of WTS registration.
            self.wts=c.WinDLL('wtsapi32',use_last_error=True)
            self.wts.WTSRegisterSessionNotification.argtypes=[w.HWND,w.DWORD]
            self.wts.WTSRegisterSessionNotification.restype=w.BOOL
            self.wts.WTSUnRegisterSessionNotification.argtypes=[w.HWND]
            self.wts.WTSUnRegisterSessionNotification.restype=w.BOOL
            self.registered=bool(self.wts.WTSRegisterSessionNotification(self.hwnd,0))
            if not self.registered:logging.warning('Session lock notifications unavailable')
        except (OSError,AttributeError,RuntimeError):logging.exception('Session registration failed')

    def handle_message(self,msg):
        if not self.active or msg.hWnd!=self.hwnd:return
        if msg.message==0x02B1 and self.registered:
            action={5:'unlock',6:'logout',7:'lock',8:'unlock'}.get(msg.wParam)
            if action:
                if action=='logout':self.callback(action)
                else:QTimer.singleShot(0,lambda a=action:self._deliver(a))
        elif msg.message==0x0218 and msg.wParam==0x12:
            QTimer.singleShot(0,lambda:self._deliver('resume'))
        elif msg.message==0x0011 or (msg.message==0x0016 and msg.wParam):
            # Never prevent Windows from completing a lock/end-session request.
            flags=int(msg.lParam)&0xffffffff
            if not flags&1:self.callback('logout' if flags&0x80000000 else 'shutdown')

    def _deliver(self,action):
        if self.active:self.callback(action)

    def close(self):
        self.active=False
        if self.registered:
            self.registered=False
            try:self.wts.WTSUnRegisterSessionNotification(self.hwnd)
            except (OSError,AttributeError,RuntimeError):logging.exception('Session unregister failed')
