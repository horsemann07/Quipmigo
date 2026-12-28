"""Shared contracts. No Qt or native imports at application-check time."""
from contextlib import nullcontext
from dataclasses import dataclass
from pathlib import Path
import os
import sys

@dataclass(frozen=True)
class Capabilities:
    name: str
    idle: bool = False
    hotkey: bool = False
    startup: bool = False
    lock: bool = False
    fullscreen: bool = False
    morning: tuple = ('time', 'startup')
    evening: tuple = ('time',)
    menu_status: bool = False

def data_directory(platform=None, home=None, environ=None):
    platform = sys.platform if platform is None else platform
    home = Path.home() if home is None else Path(home)
    environ = os.environ if environ is None else environ
    if platform == 'darwin':
        base = home / 'Library' / 'Application Support'
    elif platform == 'win32':
        base = Path(environ.get('LOCALAPPDATA') or home / 'AppData' / 'Local')
    else:
        candidate = Path(environ.get('XDG_DATA_HOME') or home / '.local' / 'share')
        base = candidate if candidate.is_absolute() else home / '.local' / 'share'
    return base / 'Quipmigo'

def resource_root():
    if sys.platform == 'darwin' and getattr(sys, 'frozen', False):
        # PyInstaller .app puts actual data in Resources, symlinks in Frameworks.
        resources = Path(sys.executable).resolve().parent.parent / 'Resources'
        if resources.is_dir():
            return resources
    return Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parents[2]))

class NoHotkey:
    registered = False
    def __init__(self, *args, **kwargs): pass
    def configure(self, *args): return False
    def close(self): pass

class NoSession:
    active = False
    registered = False
    suspended = False
    def __init__(self, *args, **kwargs): pass
    def close(self): pass

class Platform:
    capabilities = Capabilities('Unsupported platform')
    def idle_seconds(self): return None
    def fullscreen_active(self): return False
    def startup_enabled(self): return False
    def set_startup(self, enabled): raise OSError('Login launch not supported')
    def lock_workstation(self): return False
    def installation_guard(self): return nullcontext()
    def set_app_identity(self): pass
    def hotkey(self, *args, **kwargs): return NoHotkey(*args, **kwargs)
    def session(self, *args, **kwargs): return NoSession(*args, **kwargs)
    def native_event(self, *args): return False, 0
    def tray_hover(self, tray, menu, parent, enabled=True):
        from ..tray_hover import TrayHover
        return TrayHover(tray, menu, parent, enabled=False)
