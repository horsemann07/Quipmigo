"""Read only foreground geometry to suppress full-screen interruptions. No title or content reads."""
import sys, os

def fullscreen_active():
 if sys.platform!='win32':return False
 import ctypes as c
 from ctypes import wintypes as w
 try:
  user=c.WinDLL('user32',use_last_error=True)
  user.GetForegroundWindow.restype=w.HWND
  user.GetShellWindow.restype=w.HWND
  user.GetDesktopWindow.restype=w.HWND
  user.GetWindowThreadProcessId.argtypes=[w.HWND,c.POINTER(w.DWORD)]
  user.GetWindowRect.argtypes=[w.HWND,c.POINTER(w.RECT)]
  user.MonitorFromWindow.argtypes=[w.HWND,w.DWORD];user.MonitorFromWindow.restype=w.HANDLE
  class MI(c.Structure):_fields_=[('cbSize',w.DWORD),('rcMonitor',w.RECT),('rcWork',w.RECT),('dwFlags',w.DWORD)]
  user.GetMonitorInfoW.argtypes=[w.HANDLE,c.POINTER(MI)]
  hwnd=user.GetForegroundWindow()
  if not hwnd or hwnd in (user.GetShellWindow(),user.GetDesktopWindow()):return False
  pid=w.DWORD();user.GetWindowThreadProcessId(hwnd,c.byref(pid))
  if pid.value==os.getpid():return False
  r=w.RECT();mi=MI();mi.cbSize=c.sizeof(mi)
  if not user.GetWindowRect(hwnd,c.byref(r)) or not user.GetMonitorInfoW(user.MonitorFromWindow(hwnd,2),c.byref(mi)):return False
  m=mi.rcMonitor
  return r.left<=m.left+2 and r.top<=m.top+2 and r.right>=m.right-2 and r.bottom>=m.bottom-2
 except (OSError,AttributeError):return False

def startup_command():
 """Return a quoted launch command, using pythonw for source installs."""
 import subprocess
 from pathlib import Path
 exe=Path(sys.executable)
 if getattr(sys,'frozen',False):return subprocess.list2cmdline([str(exe)])
 pythonw=exe.with_name('pythonw.exe')
 if not pythonw.is_file():raise OSError('pythonw.exe is missing; use the packaged application instead')
 main=Path(__file__).resolve().parents[1]/'main.py'
 return subprocess.list2cmdline([str(pythonw),str(main)])

def startup_enabled():
 if sys.platform!='win32':return False
 import winreg
 try:
  with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Run') as k:
   value,_=winreg.QueryValueEx(k,'Quipmigo')
   return value==startup_command()
 except OSError:return False

def set_startup(enabled):
 if sys.platform!='win32':raise OSError('Windows only')
 import winreg
 with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Run',0,winreg.KEY_SET_VALUE|winreg.KEY_QUERY_VALUE) as k:
  if enabled:winreg.SetValueEx(k,'Quipmigo',0,winreg.REG_SZ,startup_command())
  else:
   try:winreg.DeleteValue(k,'Quipmigo')
   except FileNotFoundError:pass

def lock_workstation():
 """Request a normal Windows lock only after an explicit user action."""
 if sys.platform!='win32':return False
 import ctypes as c
 from ctypes import wintypes as w
 try:
  user=c.WinDLL('user32',use_last_error=True)
  user.LockWorkStation.argtypes=[]
  user.LockWorkStation.restype=w.BOOL
  return bool(user.LockWorkStation())
 except (OSError,AttributeError):return False


# Identity is shared with packaging/Quipmigo.iss and must remain stable
# across versions. The mutex is held only while the application is running.
INSTALL_MUTEX = 'Quipmigo.Desktop.Running.5D01C4EF'


def installation_guard():
    """Return a context manager that advertises the running application to Setup."""
    from contextlib import contextmanager

    @contextmanager
    def guard():
        if sys.platform != 'win32':
            yield
            return
        import ctypes as c
        from ctypes import wintypes as w
        kernel = c.WinDLL('kernel32', use_last_error=True)
        kernel.CreateMutexW.argtypes = [c.c_void_p, w.BOOL, w.LPCWSTR]
        kernel.CreateMutexW.restype = w.HANDLE
        kernel.CloseHandle.argtypes = [w.HANDLE]
        kernel.CloseHandle.restype = w.BOOL
        handle = kernel.CreateMutexW(None, False, INSTALL_MUTEX)
        if not handle:
            raise c.WinError(c.get_last_error())
        try:
            yield
        finally:
            kernel.CloseHandle(handle)
    return guard()


def set_app_identity():
    """Set an explicit Windows taskbar identity before any Qt window is created."""
    if sys.platform != 'win32':
        return
    import ctypes as c
    from ctypes import wintypes as w
    try:
        shell = c.WinDLL('shell32')
        set_id = shell.SetCurrentProcessExplicitAppUserModelID
        set_id.argtypes = [w.LPCWSTR]
        set_id.restype = c.c_long
        set_id('Quipmigo.Desktop')
    except (OSError, AttributeError):
        pass
