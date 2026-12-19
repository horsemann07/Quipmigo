"""Custom Windows hover card using the public Qt tray geometry.

No global mouse hooks, keyboard capture, screenshots, or cursor logging.
Check cursor only against the tray rectangle and verify the shell surface.
"""
import sys
import time
import logging
from PySide6.QtCore import QObject, Qt, QTimer, Slot
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QWidget, QVBoxLayout, QApplication
from .hover_logic import HoverGate, popup_location
from .polish import TraySummary

log = logging.getLogger('quipmigo')

class ShellSurface:
    """Reject stale tray rectangles when the overflow window is closed."""
    classes = frozenset(('Shell_TrayWnd','Shell_SecondaryTrayWnd',
                         'NotifyIconOverflowWindow','TopLevelWindowForOverflowXamlIsland',
                         'Windows.UI.Core.CoreWindow'))

    def __init__(self):
        import ctypes as c
        from ctypes import wintypes as w
        self.c, self.w = c, w
        u = c.WinDLL('user32', use_last_error=True)
        self.u = u
        u.GetCursorPos.argtypes = [c.POINTER(w.POINT)]
        u.GetCursorPos.restype = w.BOOL
        u.WindowFromPoint.argtypes = [w.POINT]
        u.WindowFromPoint.restype = w.HWND
        u.GetAncestor.argtypes = [w.HWND,w.UINT]
        u.GetAncestor.restype = w.HWND
        u.GetClassNameW.argtypes = [w.HWND,w.LPWSTR,c.c_int]
        u.GetClassNameW.restype = c.c_int
        u.GetShellWindow.argtypes = []
        u.GetShellWindow.restype = w.HWND
        u.GetWindowThreadProcessId.argtypes = [w.HWND,c.POINTER(w.DWORD)]
        u.GetWindowThreadProcessId.restype = w.DWORD

    def pid(self, hwnd):
        pid = self.w.DWORD()
        self.u.GetWindowThreadProcessId(hwnd,self.c.byref(pid))
        return pid.value

    def under_cursor(self):
        p = self.w.POINT()
        if not self.u.GetCursorPos(self.c.byref(p)):
            return False
        hwnd = self.u.WindowFromPoint(p)
        shell = self.u.GetShellWindow()
        if not hwnd or not shell:
            return False
        root = self.u.GetAncestor(hwnd,2) or hwnd
        name = self.c.create_unicode_buffer(256)
        self.u.GetClassNameW(root,name,len(name))
        # Explorer owns both the taskbar and Windows 11 overflow host.
        return name.value in self.classes and self.pid(root)==self.pid(shell)


class TrayHover(QObject):
    def __init__(self, tray, menu, parent=None, enabled=True):
        super().__init__(parent)
        self.tray, self.menu = tray, menu
        self.gate = HoverGate()
        self.rows = None
        self.theme = 'dark'
        self.plain_text = 'Quipmigo'
        self.surface = None
        self.window = None
        self.summary = None
        self.timer = QTimer(self)
        self.timer.setInterval(250)
        self.timer.timeout.connect(self.tick)
        if not enabled or sys.platform != 'win32':
            return
        try:
            self.surface = ShellSurface()
            F = Qt.WindowType
            self.window = QWidget(None,F.Tool|F.FramelessWindowHint|F.WindowStaysOnTopHint|F.WindowDoesNotAcceptFocus|F.WindowTransparentForInput)
            A = Qt.WidgetAttribute
            for flag in (A.WA_TranslucentBackground,A.WA_ShowWithoutActivating,A.WA_TransparentForMouseEvents):
                self.window.setAttribute(flag)
            layout = QVBoxLayout(self.window)
            layout.setContentsMargins(0,0,0,0)
            self.summary = TraySummary()
            layout.addWidget(self.summary)
            self.menu.aboutToShow.connect(self.suppress)
            self.tray.activated.connect(lambda _: self.suppress())
            self.timer.start()
        except (OSError, AttributeError, RuntimeError):
            log.exception('Custom tray hover unavailable; using native tooltip')
            self.disable()

    def disable(self):
        self.timer.stop()
        self.surface = None
        if self.window is not None:
            self.window.hide()
        self.native_tooltip(self.plain_text)

    def native_tooltip(self, value):
        if self.tray.toolTip()!=value:
            self.tray.setToolTip(value)

    def update_rows(self, rows, theme, plain_text):
        self.rows,self.theme,self.plain_text=rows,theme,plain_text
        if self.surface is None:
            self.native_tooltip(plain_text)
        elif self.summary is not None:
            self.summary.update_rows(rows,theme)
            if self.window.isVisible():
                self.window.adjustSize()

    def set_style(self, style):
        if self.window is not None:
            self.window.setStyleSheet(style)

    @Slot()
    def suppress(self):
        self.gate.reset(suppress=True)
        if self.window is not None:
            self.window.hide()

    @Slot()
    def tick(self):
        if self.surface is None or self.window is None:
            return
        try:
            rect=self.tray.geometry()
            valid=self.tray.isVisible() and rect.isValid() and 8<=rect.width()<=128 and 8<=rect.height()<=128
            self.native_tooltip('' if valid else self.plain_text)
            pos=QCursor.pos()
            over=valid and rect.contains(pos) and self.surface.under_cursor()
            blocked=self.menu.isVisible() or QApplication.activeModalWidget() is not None
            show=self.gate.update(bool(over),blocked,time.monotonic()) and self.rows is not None
            if not show:
                self.window.hide()
                return
            screen=QApplication.screenAt(rect.center())
            if screen is None:
                self.window.hide()
                return
            work=screen.availableGeometry()
            self.window.adjustSize()
            anchor=rect.getRect()
            self.window.move(*popup_location(anchor,(self.window.width(),self.window.height()),work.getRect()))
            if not self.window.isVisible():
                self.window.show()
                self.window.raise_()
        except (OSError,AttributeError,RuntimeError,TypeError):
            log.exception('Tray hover failed; using native tooltip')
            self.disable()

    def close(self):
        self.timer.stop()
        self.surface = None
        try:
            self.timer.timeout.disconnect(self.tick)
        except (RuntimeError, TypeError):
            pass
        if self.window is not None:
            self.window.close()
