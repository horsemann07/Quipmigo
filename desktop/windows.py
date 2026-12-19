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
   value,_=winreg.QueryValueEx(k,'DexMate')
   return value==startup_command()
 except OSError:return False

def set_startup(enabled):
 if sys.platform!='win32':raise OSError('Windows only')
 import winreg
 with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Run',0,winreg.KEY_SET_VALUE|winreg.KEY_QUERY_VALUE) as k:
  if enabled:winreg.SetValueEx(k,'DexMate',0,winreg.REG_SZ,startup_command())
  else:
   try:winreg.DeleteValue(k,'DexMate')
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
