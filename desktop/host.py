"""Qt cross-platform desktop host for the approved local 3D renderer."""
import json, logging, time, sys, sqlite3
from datetime import datetime
from pathlib import Path
from uuid import uuid4
from PySide6.QtCore import Qt, QUrl, QTimer, QLockFile, Signal, QCoreApplication, QEvent
from PySide6.QtGui import QColor, QCursor, QIcon, QPixmap, QPainter, QFont, QAction, QShortcut, QKeySequence
from PySide6.QtWidgets import (QApplication,QWidget,QMainWindow,QSystemTrayIcon,QMenu,QLabel,QPushButton,QComboBox,QCheckBox,QSpinBox,QVBoxLayout,QHBoxLayout,QGridLayout,QFrame,QStackedWidget,QMessageBox,QScrollArea,QTabWidget)
from PySide6.QtWebEngineCore import QWebEnginePage,QWebEngineProfile,QWebEngineSettings,QWebEngineUrlRequestInterceptor
from PySide6.QtWebEngineWidgets import QWebEngineView
from .duo import DUO_SKILLS,SCENES,dialogue as duo_dialogue
from .performance import PerformanceRotation,GROGU_CONTEXT,TITLES
from .core import VERSION,ROOT,SKILLS,CHARACTERS,GROGU_SKILLS,choose_character,EVENTS,LANGUAGES,HUMOURS,SPEEDS,Settings,blocked,popup_position,HOTKEY_MODIFIERS,HOTKEY_KEYS,hotkey_parts,response_expired,MORNING_TRIGGERS,EVENING_TRIGGERS,EVENING_SESSION_TRIGGERS
from .platforms import platform_api
fullscreen_active=platform_api.fullscreen_active
startup_enabled=platform_api.startup_enabled
set_startup=platform_api.set_startup
lock_workstation=platform_api.lock_workstation
from .release import local_renderer_allowed,verify_runtime
from .recovery import decode_snapshot,recovery_reason,fallback_line
from .comedy import DesktopComedy
from tasks.deadlines import deadline_preview
from tasks.store import TaskStore, day
from tasks.hydration import HydrationStore, water_label, liters
from .celebration import WaterCelebration
from .reminder_art import ReminderArtwork, WaterGauge
from .tasks_ui import TaskPage, TaskDialog, PlanDialog, ReviewDialog, failure, ERRORS
from tasks.reminders import Scheduler, ReviewStore, Reminder
SessionEvents=platform_api.session
idle_seconds=platform_api.idle_seconds
dispatch_native_event=platform_api.native_event
QuickHotkey=platform_api.hotkey
from .reminder_status import overview, tray_text
from .polish import ScheduleTime, controls_style, ReminderCard, TimeoutControl, COLORS, accent, reminder_graphic, set_reminder_graphic
TrayHover=platform_api.tray_hover
log=logging.getLogger('quipmigo')
F=Qt.WindowType

def icon():
 branded=QIcon(str(ROOT/'assets/branding'/('symbol.png' if platform_api.capabilities.name=='macOS' else 'quipmigo.ico')))
 if not branded.isNull():return branded
 p=QPixmap(64,64);p.fill(Qt.GlobalColor.transparent);q=QPainter(p);q.setRenderHint(QPainter.RenderHint.Antialiasing);q.setBrush(QColor('#dc354f'));q.setPen(Qt.PenStyle.NoPen);q.drawRoundedRect(3,3,58,58,15,15);q.setPen(QColor('white'));q.setFont(QFont('Segoe UI',32,QFont.Weight.Bold));q.drawText(p.rect(),Qt.AlignmentFlag.AlignCenter,'Q');q.end();return QIcon(p)

def plain(text='',role=''):
 l=QLabel(text);l.setTextFormat(Qt.TextFormat.PlainText);l.setWordWrap(True)
 if role:l.setObjectName(role)
 return l

def button(text,fn,primary=False):
 b=QPushButton(text);b.clicked.connect(fn)
 if primary:b.setObjectName('primary')
 return b

def combo(options,value):
 c=QComboBox()
 for k,v in options.items():c.addItem(v,k)
 c.setCurrentIndex(max(0,c.findData(value)));return c

def card(title,subtitle=None):
 f=QFrame();f.setObjectName('card');v=QVBoxLayout(f);v.setContentsMargins(18,15,18,15);v.setSpacing(10);v.addWidget(plain(title,'sectionTitle'))
 if subtitle:v.addWidget(plain(subtitle,'muted'))
 return f,v

def style(theme):
 dark=theme=='dark';bg='#10141e' if dark else '#eae4d7';panel='#1a2231' if dark else '#f5efe3';control='#252f42' if dark else '#e6dece';edge='#374257' if dark else '#d0c6b4';fg='#f4f6fc' if dark else '#39342d';muted='#9dacc3' if dark else '#6b6051'
 ui=(ROOT/'assets/ui').as_posix();font='Segoe UI' if sys.platform=='win32' else QApplication.font().family()
 return f'''QWidget{{font-family:'{font}';font-size:13px;color:{fg};}} QMainWindow,QWidget#dashboard,QScrollArea,QScrollArea>QWidget>QWidget{{background:{bg};}} QFrame#card,QFrame#nav{{background:{panel};border:1px solid {edge};border-radius:14px;}} QLabel#title{{font-size:27px;font-weight:700;}} QLabel#sectionTitle{{font-size:17px;font-weight:650;}} QLabel#muted{{color:{muted};}} QLabel#accent{{color:{'#ff8b9a' if dark else '#ad2342'};font-weight:700;}} QLabel#joke{{font-size:16px;font-weight:500;}} QPushButton,QComboBox,QSpinBox,QLineEdit,QDateEdit{{background:{control};border:1px solid {edge};border-radius:8px;padding:9px 12px;min-height:17px;}} QPushButton:hover{{border:1px solid #e34b62;}} QPushButton:disabled{{color:{muted};}} QPushButton#primary{{background:#d6324f;color:white;border:1px solid #ed6077;font-weight:650;}} QPushButton#primary:hover{{background:#bc2843;}} QCheckBox{{spacing:9px;padding:5px;}} QComboBox QAbstractItemView{{background:{panel};color:{fg};selection-background-color:#a73350;selection-color:white;}} QTableWidget,QListWidget{{background:{panel};border:1px solid {edge};border-radius:8px;gridline-color:{edge};selection-background-color:#a73350;selection-color:white;}} QHeaderView::section{{background:{control};color:{fg};padding:8px;border:0;border-bottom:1px solid {edge};}} QDialog{{background:{bg};}} QMenu{{background:{panel};color:{fg};border:1px solid {edge};padding:5px;}} QMenu::item{{padding:8px 22px;}} QMenu::item:selected{{background:#a73350;color:white;}}''' + controls_style(theme) + f'''
 QFrame#overviewCard{{background:{panel};border:1px solid {edge};border-radius:13px;}}
 QLabel#metricPending,QLabel#metricDone,QLabel#metricOverdue,QLabel#waterMetric{{font-size:24px;font-weight:750;}}
 QLabel#metricPending{{color:{'#e9f1ff' if dark else '#263548'};}}
 QLabel#metricDone{{color:{'#4ade80' if dark else '#15803d'};}}
 QLabel#metricOverdue{{color:{'#fb7185' if dark else '#b91c1c'};}}
 QLabel#waterMetric{{color:{'#38bdf8' if dark else '#0369a1'};}}
 QPushButton#navButton{{text-align:left;background:transparent;border:1px solid transparent;color:{muted};padding:9px 10px;font-weight:600;}}
 QPushButton#navButton:checked{{background:{'#253951' if dark else '#e0e2d6'};border:1px solid {'#405c80' if dark else '#bdc8b6'};color:{fg};}}
 QPushButton#navButton:hover{{background:{control};color:{fg};}}
 QPlainTextEdit,QTextBrowser{{background:{panel};color:{fg};border:1px solid {edge};border-radius:8px;padding:7px;selection-background-color:#4356a8;selection-color:white;}}
 QTabWidget::pane{{border:0;}}
 QCheckBox{{spacing:8px;padding:3px 2px;}}
 QCheckBox::indicator,QListWidget::indicator{{width:18px;height:18px;image:url("{ui}/check-{'dark' if dark else 'light'}.png");}}
 QCheckBox::indicator:checked,QListWidget::indicator:checked{{image:url("{ui}/check-checked.png");}}
 QCheckBox:disabled{{color:{muted};}}
 QCheckBox::indicator:disabled:unchecked,QListWidget::indicator:disabled:unchecked{{image:url("{ui}/check-disabled.png");}}
 QTimeEdit{{background:{control};border:1px solid {edge};border-radius:8px;padding:5px 30px 5px 12px;font-size:17px;font-weight:650;min-height:26px;}}
 QTableWidget::item{{padding:5px 7px;}}
 QListWidget::item{{min-height:30px;padding:4px 6px;}}
 QTableWidget#taskTable::item:selected,QListWidget::item:selected{{background:{'#4356a8' if dark else '#3157b5'};color:white;}}
 QTableWidget#taskTable::item:selected:!active,QListWidget::item:selected:!active{{background:{'#4356a8' if dark else '#3157b5'};color:white;}}
 QTableWidget#taskTable::item:hover:!selected{{background:{'#283b56' if dark else '#e3e4d7'};}}
 QWidget#taskPage QTabBar::tab{{padding:7px 13px;margin-right:4px;}}
 QWidget#taskPage QLineEdit,QWidget#taskPage QComboBox,QWidget#taskPage QPushButton{{min-height:18px;padding-top:6px;padding-bottom:6px;}}
 QWidget#taskPage QComboBox{{padding-left:10px;padding-right:24px;}}
 QWidget#taskPage QComboBox::drop-down{{width:23px;}}
 QWidget#taskPage QCheckBox{{spacing:6px;padding:2px 0;}}
 QWidget#taskPage QPushButton:checked{{background:{'#344d76' if dark else '#d6ddce'};border:1px solid {'#5d7aba' if dark else '#9ba88b'};}}
 QWidget#taskPage QFrame#taskFilterPanel{{background:{panel};border:1px solid {edge};border-radius:8px;}}
 QTableWidget#taskTable{{border:1px solid {edge};border-radius:9px;gridline-color:transparent;alternate-background-color:{'#1d2736' if dark else '#eee7d8'};}}
 QTableWidget#taskTable QHeaderView::section{{padding:10px 8px;border:0;border-bottom:1px solid {edge};font-size:12px;font-weight:650;}}
 QTableWidget#taskTable::item{{padding:5px 8px;border-bottom:1px solid {'#283344' if dark else '#e1d8c8'};}}
 QMenu::item{{padding:6px 16px;}}
 QTableWidget{{alternate-background-color:{'#202a3b' if dark else '#eee7d8'};}}
 '''

class LocalOnly(QWebEngineUrlRequestInterceptor):
 def __init__(self,path,parent=None):super().__init__(parent);self.path=Path(path).resolve()
 def allowed(self,url):
  return local_renderer_allowed(self.path,url.toLocalFile(),local=url.isLocalFile(),query=url.query(),host=url.host())
 def interceptRequest(self,info):
  if not self.allowed(info.requestUrl()):info.block(True)

class LocalPage(QWebEnginePage):
 def __init__(self,profile,policy,parent=None):super().__init__(profile,parent);self.policy=policy
 def acceptNavigationRequest(self,url,kind,main):return self.policy.allowed(url)
 def createWindow(self,kind):return None
 def javaScriptConsoleMessage(self,level,message,line,source):
  if level==QWebEnginePage.JavaScriptConsoleMessageLevel.ErrorMessageLevel:log.error('Renderer JS line %s: %s',line,str(message)[:500])

class Overlay(QWidget):
 loaded=Signal(bool)
 failed=Signal(str)
 def __init__(self,profile,policy,cpu=False):
  super().__init__(None,F.Tool|F.FramelessWindowHint|F.WindowStaysOnTopHint|F.WindowTransparentForInput|F.WindowDoesNotAcceptFocus)
  self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground);self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating);self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
  self.view=QWebEngineView(self);self.view.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu);self.view.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground);self.view.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents);self.view.setFocusPolicy(Qt.FocusPolicy.NoFocus)
  self.page=LocalPage(profile,policy,self.view);self.page.setBackgroundColor(QColor(0,0,0,0));self.view.setPage(self.page);self.page.featurePermissionRequested.connect(lambda origin,feature:self.page.setFeaturePermission(origin,feature,QWebEnginePage.PermissionPolicy.PermissionDeniedByUser))
  s=self.page.settings();A=QWebEngineSettings.WebAttribute
  for a in [A.LocalContentCanAccessRemoteUrls,A.LocalContentCanAccessFileUrls,A.JavascriptCanOpenWindows,A.JavascriptCanAccessClipboard,A.PluginsEnabled,A.ErrorPageEnabled,A.FullScreenSupportEnabled]:s.setAttribute(a,False)
  s.setAttribute(A.LocalStorageEnabled,True)
  layout=QVBoxLayout(self);layout.setContentsMargins(0,0,0,0);layout.addWidget(self.view)
  self.view.loadFinished.connect(self.loaded);self.page.renderProcessTerminated.connect(lambda status,code:self.failed.emit(f'Renderer exited ({code}). Try again or use --cpu.'))
  self.url=QUrl.fromLocalFile(str(policy.path));self.url.setFragment('cpu' if cpu else 'auto')
 def load(self):self.view.load(self.url)
 def js(self,code,callback=None):
  if callback is None:self.page.runJavaScript(code)
  else:self.page.runJavaScript(code,callback)

class ReminderPopup(QWidget):
 def __init__(self,host):
  super().__init__(None,F.Tool|F.FramelessWindowHint|F.WindowStaysOnTopHint|F.WindowDoesNotAcceptFocus);self.host=host;self.setObjectName('popup');self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating);self.setFixedWidth(365);self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
  outer=QVBoxLayout(self);outer.setContentsMargins(0,0,0,0);self.panel=QFrame();self.panel.setObjectName('polishCard');outer.addWidget(self.panel);v=QVBoxLayout(self.panel);v.setContentsMargins(15,13,15,13);v.setSpacing(9);self.title=plain('WATER REMINDER','popupTitle');self.line=plain('','popupJoke');header=QHBoxLayout();self.symbol=reminder_graphic('water',30);header.addWidget(self.symbol);header.addWidget(self.title,1);v.addLayout(header);self.water_summary=plain('','smallMuted');v.addWidget(self.water_summary);self.artwork=ReminderArtwork();v.addWidget(self.artwork);v.addWidget(self.line);self.deadline=plain('','smallMuted');self.deadline.setObjectName('deadlineDetails');self.deadline.hide();v.addWidget(self.deadline);self.row=QWidget();r=QHBoxLayout(self.row);r.setContentsMargins(0,0,0,0);r.setSpacing(7)
  self.done=button('Done',lambda:self.host.respond('done'),True);self.snooze=button('Snooze',lambda:self.host.respond('snooze'));self.dismiss=button('Dismiss',lambda:self.host.respond('defer' if self.host.scheduled and self.host.scheduled.event=='evening' else 'dismiss'))
  for b in (self.done,self.snooze,self.dismiss):b.setFocusPolicy(Qt.FocusPolicy.NoFocus);r.addWidget(b)
  v.addWidget(self.row);self.confirm_water=button('Log water (actual)',lambda:self.host.respond('log_water'),True);v.addWidget(self.confirm_water);self.confirm_water.hide();self.hint=plain('Reminder','smallMuted');v.addWidget(self.hint)
 def update_content(self,s,area):
  scheduled=self.host.scheduled
  presentation=s.get('event');event=presentation if presentation in COLORS else 'entertainment';skill_only=bool((self.host.payload or {}).get('skill_preview'));set_reminder_graphic(self.symbol,event,30);c=accent(event,self.host.settings.theme);self.title.setStyleSheet(f'color:{c};');self.panel.setStyleSheet(f'QFrame#polishCard{{border:1px solid {c};border-radius:13px;}}');self.done.setText('Review tasks' if event=='evening' else 'Choose priorities' if event=='morning' else 'View tasks' if event=='deadline' else 'Done');self.done.setStyleSheet(f'background:{c};color:{"#101827" if self.host.settings.theme=="dark" else "white"};font-weight:700;')
  self.hint.setText((scheduled.date+' · Dismiss skips this reminder for that date') if scheduled and event in ('morning','evening') else ('Snooze: '+str(self.host.settings.snooze_minutes)+' active minutes') if scheduled else 'Preview · dismiss does not change daily status' if event in ('morning','evening') else 'Manual preview · timers unchanged')
  self.title.setText(TITLES.get(presentation,TITLES['entertainment']).upper() if s['mode']=='talk' else str(s.get('title','')).upper());self.line.setText(str(s.get('line','')));self.row.setVisible(s['mode']=='talk');self.snooze.setVisible(event!='deadline');self.snooze.setText(f'Snooze {self.host.settings.snooze_minutes} min');self.snooze.setEnabled(event not in ('entertainment','deadline'))
  self.dismiss.setText('Next lock/shutdown' if event=='evening' and scheduled else 'Dismiss')
  if event=='evening':self.done.setText('Review');self.snooze.setText(f'Snooze {self.host.settings.snooze_minutes} min');self.hint.setText(('Review '+scheduled.date+' · No auto-dismiss · Next lock/shutdown defers review') if scheduled else 'Preview · No auto-dismiss')
  review_day=scheduled.date if event=='evening' and scheduled and scheduled.date else day()
  try:total=self.host.hydration.summary(review_day)['total_ml']
  except ERRORS:log.exception('Water summary unavailable');total=None
  self.artwork.configure(event,total);self.artwork.setVisible(s['mode']=='talk' or event=='water')
  self.water_summary.setText(('Water today: ' if review_day==day() else 'Water on '+review_day+': ')+(water_label(total) if total is not None else 'Unavailable'))
  self.water_summary.setVisible(event in ('water','evening'))
  self.confirm_water.setVisible(event=='water' and s['mode']=='talk' and not scheduled and not skill_only)
  self.confirm_water.setText(f'Log {self.host.water_amount} mL (actual)')
  if event=='water' and s['mode']=='talk':
   serving=self.host.water_amount if scheduled else self.host.settings.water_serving_ml
   self.done.setText(f'Done +{serving} mL' if scheduled else 'Done (preview)')
   self.hint.setText(f'Log {serving} mL when you press Done · Snooze/Dismiss log nothing' if scheduled else 'Preview Done logs nothing; use Log water to confirm actual intake.')
  if event=='water' and s['mode']=='reaction' and self.host.water_logged:self.hint.setText(f'{self.host.water_amount} mL added to today’s log')
  if event=='deadline':self.hint.setText('Daily deadline alert · completed tasks are excluded')
  if skill_only:
   self.done.setText('Done (preview)');self.snooze.setEnabled(False);self.hint.setText('Skill preview · no tasks, timers or water logs changed')
  details=deadline_preview(self.host.deadline_rows,self.host.deadline_day) if event in ('morning','deadline') and s['mode']=='talk' else ''
  self.deadline.setText(('UPCOMING DEADLINES\n' if event=='morning' else '')+details)
  self.deadline.setStyleSheet('QLabel{background:#3f242c;color:#fecaca;padding:8px;border-radius:8px;font-size:12px;}' if self.host.settings.theme=='dark' else 'QLabel{background:#efe0d8;color:#9f1239;padding:8px;border-radius:8px;font-size:12px;}')
  self.deadline.setVisible(bool(details));self.adjustSize();root=s.get('root') or {'x':.5,'y':.65}
  # Position once per popup phase rather than jittering with every body gesture.
  self.anchor_root=dict(root);self.move(*popup_position((area.x(),area.y(),area.width(),area.height()),(self.width(),self.height()),root));self.show();self.raise_()

class Dashboard(QMainWindow):
 def __init__(self,host):
  super().__init__();self.host=host;self.setWindowTitle(f'Quipmigo · {VERSION}'+(' · MACOS SIMULATOR' if host.simulation else ''));self.setWindowIcon(host.icon);self.resize(1120,730);self.setMinimumSize(940,650)
  main=QWidget();main.setObjectName('dashboard');self.setCentralWidget(main);outer=QHBoxLayout(main);outer.setContentsMargins(14,14,14,14);outer.setSpacing(12)
  nav=QFrame();nav.setObjectName('nav');nav.setFixedWidth(170);nv=QVBoxLayout(nav);nv.setContentsMargins(14,20,14,16);nv.setSpacing(9);nv.addWidget(plain('QUIPMIGO','sectionTitle'));nv.addSpacing(14);self.stack=QStackedWidget();outer.addWidget(nav);outer.addWidget(self.stack,1)
  # Preserve internal page IDs for tray actions and existing integrations.
  self.nav_buttons=[None]*(8 if host.simulation else 7)
  for i,name in [(0,'⌂  Overview'),(5,'◷  Reminders'),(1,'✓  Tasks'),(2,'✦  Character'),(6,'▤  Notes'),(3,'⚙  Settings'),(4,'◉  Diagnostics')]:
   b=button(name,lambda checked=False,i=i:self.stack.setCurrentIndex(i));b.setObjectName('navButton');b.setCheckable(True);
   if i==4:nv.addStretch()
   nv.addWidget(b);self.nav_buttons[i]=b
  if host.simulation:
   b=button("macOS Simulator",lambda:self.stack.setCurrentIndex(7));b.setCheckable(True);b.setObjectName("navButton");nv.addWidget(b);self.nav_buttons[7]=b
  nv.addSpacing(6);nv.addWidget(plain('v'+VERSION,'smallMuted'));nv.addWidget(button('Hide to tray',self.close));nv.addWidget(button('Exit Quipmigo',host.quit))
  self.status=plain('Ready','accent');self.backend=plain('Renderer not loaded','muted');self.status2=plain('No performance running','muted');self.reminder_checks={};self.home();self.tasks_page();self.character();self.settings_page();self.diagnostics();self.reminders_page();self.notes_page();self.add_simulator();self.stack.currentChanged.connect(self.page_changed);self.page_changed(0);self.task_page.refresh()
 def add_simulator(self):
  if self.host.simulation:
   from .platforms.simulation_ui import build_simulation_page
   self.simulation_status=build_simulation_page(self,self.host)
 def page_changed(self,i):
  for index,b in enumerate(self.nav_buttons):b.setChecked(index==i)
  if i in (0,1):self.task_page.refresh()
 def page(self,title,subtitle='',scrollable=True):
  # Maximum content width, centred at large desktop resolutions.
  frame=QWidget();outer=QHBoxLayout(frame);outer.setContentsMargins(0,0,0,0);outer.setSpacing(0);outer.addStretch(1)
  p=QWidget();p.setMaximumWidth(1160);outer.addWidget(p,1000);outer.addStretch(1)
  v=QVBoxLayout(p);v.setContentsMargins(8,3,8,5);v.setSpacing(10)
  if title:v.addWidget(plain(title,'title'))
  if subtitle:v.addWidget(plain(subtitle,'muted'))
  if scrollable:
   scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(QFrame.Shape.NoFrame);scroll.setWidget(frame);self.stack.addWidget(scroll)
  else:self.stack.addWidget(frame)
  return v
 def home(self):
  v=self.page('Overview');v.setSpacing(9)
  top=QHBoxLayout();top.setSpacing(12)
  f,c=card('Today’s tasks');f.setObjectName('overviewCard');c.setContentsMargins(15,11,15,11);c.setSpacing(7);metrics=QHBoxLayout();metrics.setSpacing(10);self.task_metrics={}
  for key,name,tone in [('pending','Pending','metricPending'),('done','Completed','metricDone'),('overdue','Overdue','metricOverdue')]:
   box=QVBoxLayout();box.setSpacing(1);n=plain('0',tone);self.task_metrics[key]=n;box.addWidget(n);box.addWidget(plain(name,'smallMuted'));metrics.addLayout(box,1)
  c.addLayout(metrics);self.task_overview=plain('No priorities selected','smallMuted');c.addWidget(self.task_overview);c.addStretch()
  r=QHBoxLayout();r.setSpacing(7);r.addWidget(button('Open tasks',lambda:self.stack.setCurrentIndex(1),True));self.quick_button=button('Quick add',self.host.quick_task);r.addWidget(self.quick_button);c.addLayout(r);top.addWidget(f,1)
  f,c=card('Water today');f.setObjectName('overviewCard');c.setContentsMargins(15,11,15,11);c.setSpacing(7);r=QHBoxLayout();r.setSpacing(10);self.water_art=WaterGauge();r.addWidget(self.water_art);n=QVBoxLayout();n.setSpacing(1);self.water_amount_label=plain('0 L','waterMetric');n.addWidget(self.water_amount_label);self.water_ml_label=plain('0 mL','muted');n.addWidget(self.water_ml_label);self.water_total=plain('0 servings','smallMuted');n.addWidget(self.water_total);r.addLayout(n,1);c.addLayout(r)
  r=QHBoxLayout();r.setSpacing(7);self.water_log=button('Log water',self.host.log_water,True);self.water_undo=button('Undo',self.host.undo_water);r.addWidget(self.water_log);r.addWidget(self.water_undo);r.addStretch();c.addLayout(r);top.addWidget(f,1);v.addLayout(top)
  heading=QHBoxLayout();heading.addWidget(plain('Reminders','sectionTitle'));heading.addStretch();heading.addWidget(button('Schedule settings',lambda:self.open_schedule_settings()));v.addLayout(heading)
  self.reminder_rows={};self.reminder_toggles={};self.add_reminder_cards(v,self.reminder_rows)
  self.reminder_toggles={event:widget.toggle for event,widget in self.reminder_rows.items()}
  f,c=card('Status');f.setObjectName('overviewCard');c.setContentsMargins(15,11,15,11)
  r=QHBoxLayout();r.addWidget(self.status,1);r.addWidget(self.backend);c.addLayout(r);v.addWidget(f);v.addStretch()
 def add_reminder_cards(self,v,rows):
  g=QGridLayout();g.setContentsMargins(0,0,0,0);g.setHorizontalSpacing(12);g.setVerticalSpacing(10)
  for i,(event,name) in enumerate([('water','Water'),('movement','Walking & stretching'),('morning','Morning planning'),('evening','Evening review')]):
   widget=ReminderCard(event,name,self.host,compact=True);g.addWidget(widget,i//2,i%2);rows[event]=widget
  g.setColumnStretch(0,1);g.setColumnStretch(1,1);v.addLayout(g)
 def update_task_metrics(self,stats,plan):
  for k,l in self.task_metrics.items():l.setText(str(stats[k]))
  self.task_overview.setText('No priorities selected today' if not plan else f"Today: {sum(t['status']=='done' for t in plan['tasks'])}/{len(plan['tasks'])} priorities done")
 def open_schedule_settings(self):
  self.stack.setCurrentIndex(5);self.reminder_tabs.setCurrentIndex(2)
 def tasks_page(self):
  v=self.page('','',scrollable=False);self.task_page=TaskPage(self.host);v.addWidget(self.task_page,1)
 def character(self):
  v=self.page('Character & skills');f,c=card('Performance controls');self.entrance=combo(SKILLS,self.host.settings.entrance);self.speed=combo(SPEEDS,self.host.settings.speed);self.language=combo(LANGUAGES,self.host.settings.language);self.humour=combo(HUMOURS,self.host.settings.humour)
  self.character_choice=combo(CHARACTERS,self.host.settings.character)
  self.character_choice.currentIndexChanged.connect(lambda _:self.host.change('character',self.character_choice.currentData()))
  self.entrance.setToolTip('Automatic rotates through skills. Select a specific character to choose a manual skill.')
  grid=QGridLayout();grid.setHorizontalSpacing(18);grid.setVerticalSpacing(12);grid.addWidget(plain('Character'),0,0);grid.addWidget(self.character_choice,0,1)
  for i,(label,key,widget) in enumerate([('Entrance / skill','entrance',self.entrance),('Playback speed','speed',self.speed),('Dialogue language','language',self.language),('Humour','humour',self.humour)]):
   grid.addWidget(plain(label),i+1,0);grid.addWidget(widget,i+1,1)
   if key=='entrance':widget.currentIndexChanged.connect(lambda _:self.host.change('duo_skill' if self.host.settings.character=='duo' else 'grogu_skill' if self.host.settings.character=='grogu' else 'entrance',self.entrance.currentData()))
   else:widget.currentIndexChanged.connect(lambda _,key=key,widget=widget:self.host.change(key,widget.currentData()))
  self.update_character_controls()
  grid.setColumnMinimumWidth(0,145);grid.setColumnStretch(1,1);c.addLayout(grid)
  r=QHBoxLayout();r.addStretch();r.addWidget(button('Preview selected skill',self.host.preview_skill,True));c.addLayout(r);v.addWidget(f)
  f,c=card('Actions');r=QHBoxLayout();self.preview_event=combo({'water':'Water','movement':'Walk / stretch','morning':'Morning','evening':'Evening','entertainment':'Surprise me'},'water');r.addWidget(self.preview_event,1);r.addWidget(button('Preview',lambda:self.host.start(self.preview_event.currentData()),True));r.addWidget(button('Stop',self.host.stop));c.addLayout(r);v.addWidget(f);v.addStretch()
 def update_character_controls(self):
  character=self.host.settings.character;options=DUO_SKILLS if character=='duo' else GROGU_SKILLS if character=='grogu' else SKILLS;value=self.host.settings.duo_skill if character=='duo' else self.host.settings.grogu_skill if character=='grogu' else self.host.settings.entrance
  if character=='random':options={'random':'Automatic'};value='random'
  self.entrance.blockSignals(True);self.entrance.clear()
  for key,label in options.items():self.entrance.addItem(label,key)
  self.entrance.setCurrentIndex(max(0,self.entrance.findData(value)));self.entrance.setEnabled(character!='random');self.entrance.blockSignals(False)
 def notes_page(self):
  v=self.page('Notes');v.addWidget(plain('Coming later.','muted'));v.addStretch()
 def settings_page(self):
  v=self.page('Settings','Changes are saved automatically.');self.settings_tabs=QTabWidget();self.settings_tabs.setDocumentMode(True);v.addWidget(self.settings_tabs,1)
  p=QWidget();general=QVBoxLayout(p);general.setContentsMargins(0,10,0,5);general.setSpacing(12);self.settings_tabs.addTab(p,'General')
  self.general_controls(general)
 def reminders_page(self):
  v=self.page('Reminders');self.reminder_tabs=QTabWidget();self.reminder_tabs.setDocumentMode(True);v.addWidget(self.reminder_tabs,1)
  def tab(name):
   p=QWidget();l=QVBoxLayout(p);l.setContentsMargins(0,10,0,5);l.setSpacing(12);self.reminder_tabs.addTab(p,name);return l
  def toggle(key,name,layout):
   w=QCheckBox(name);w.setChecked(getattr(self.host.settings,key));w.toggled.connect(lambda value:self.host.change(key,value));layout.addWidget(w);self.reminder_checks[key]=w;return w
  def spin(key,title,maxval,unit,layout,step=1):
   w=QSpinBox();w.setRange(1,maxval);w.setSuffix(' '+unit);w.setSingleStep(step);w.setValue(getattr(self.host.settings,key));w.setMaximumWidth(125);w.valueChanged.connect(lambda val:self.host.change(key,val));r=QHBoxLayout();r.addWidget(plain(title),1);r.addWidget(w);layout.addLayout(r);return w
  live=tab('Status');self.reminder_page_rows={};self.add_reminder_cards(live,self.reminder_page_rows)
  f,c=card('Water today');r=QHBoxLayout();self.reminder_water_total=plain('0 L','waterMetric');r.addWidget(self.reminder_water_total,1);self.reminder_water_log=button('Log water',self.host.log_water,True);self.reminder_water_undo=button('Undo',self.host.undo_water);r.addWidget(self.reminder_water_log);r.addWidget(self.reminder_water_undo);c.addLayout(r);live.addWidget(f)
  r=QHBoxLayout();r.addWidget(button('Plan today',self.host.choose_plan));r.addWidget(button('Review now',self.host.manual_review));
  if platform_api.capabilities.lock:r.addWidget(button('Review && lock',self.host.review_and_lock))
  live.addLayout(r);live.addStretch()
  breaks=tab('Break timers');row=QHBoxLayout();row.setSpacing(12)
  f,c=card('Hydration & movement');toggle('water_enabled','Water reminders',c);toggle('water_celebrations','Water milestone celebrations',c);spin('water_minutes','Reminder interval',180,'min',c);self.water_serving=spin('water_serving_ml','Amount per Done',2000,'mL',c,25);c.addWidget(plain('Records only the amount you confirm.','smallMuted'));c.addSpacing(12);toggle('movement_enabled','Walking & stretching',c);spin('movement_minutes','Reminder interval',240,'min',c);c.addWidget(plain('Five inactive minutes reset the movement timer.','smallMuted'));c.addStretch();row.addWidget(f,1)
  f,c=card('Response behavior');spin('snooze_minutes','Snooze duration',30,'min',c);self.timeout=TimeoutControl(self.host.settings.response_timeout);self.timeout.setToolTip('Applies to other reminders. Evening review always waits for your response.');self.timeout.valueChanged.connect(lambda val:self.host.change('response_timeout',val));c.addWidget(self.timeout)
  self.dnd=QCheckBox('Do not disturb');self.dnd.setChecked(self.host.settings.dnd);self.dnd.toggled.connect(lambda val:self.host.change('dnd',val));c.addWidget(self.dnd)
  self.fullscreen=QCheckBox('Suppress over full-screen apps');self.fullscreen.setChecked(self.host.settings.fullscreen);self.fullscreen.setEnabled(platform_api.capabilities.fullscreen);self.fullscreen.toggled.connect(lambda val:self.host.change('fullscreen',val));c.addWidget(self.fullscreen);c.addStretch();row.addWidget(f,1);breaks.addLayout(row);breaks.addStretch()
  daily=tab('Daily schedule');row=QHBoxLayout();row.setSpacing(12);self.daily_clocks={};self.trigger_checks={}
  for event,title in [('morning','Morning planning'),('evening','Evening review')]:
   f,c=card(title);c.setSpacing(6);toggle(event+'_enabled','Enabled',c)
   picker=ScheduleTime(getattr(self.host.settings,event+'_time'),event);picker.changed.connect(lambda value,e=event:self.host.change(e+'_time',value));self.daily_clocks[event]=picker;c.addWidget(picker)
   c.addWidget(plain('Show when…','sectionTitle'))
   trigger_labels={'time':'Time reached while active','startup':'App starts / Windows sign-in','unlock':'Screen unlocks','resume':'Laptop resumes from sleep','lock':'Lock screen (Review & lock / next session)','logout':'Sign out','shutdown':'Shutdown / restart'}
   for key in (MORNING_TRIGGERS if event=='morning' else EVENING_TRIGGERS):
    label=trigger_labels[key]
    if platform_api.capabilities.name=='macOS':label={'startup':'App starts / login','lock':'Session inactive / next session','unlock':'Session becomes active','resume':'Laptop resumes from sleep','shutdown':'Power off (best effort)'}.get(key,label)
    check=QCheckBox(label);check.setEnabled(key in (platform_api.capabilities.morning if event=="morning" else platform_api.capabilities.evening));check.setChecked(key in getattr(self.host.settings,event+'_triggers'));self.trigger_checks[(event,key)]=check
    check.toggled.connect(lambda value,e=event,k=key:self.change_trigger(e,k,value));c.addWidget(check)
   if event=='morning':c.addWidget(plain('A start, unlock or resume before the selected time waits until that time.','smallMuted'))
   else:c.addWidget(plain('Only end-of-session events at or after the selected time qualify.','smallMuted'))
   c.addStretch();row.addWidget(f,1)
  daily.addLayout(row);daily.addWidget(plain('Use Review & lock for a review before locking. Normal Windows lock, sign-out and shutdown queue it for the next session. Evening reviews never auto-dismiss.' if platform_api.capabilities.lock else 'Supported session events queue a review for the next active session. Native notifications are best effort. Evening reviews never auto-dismiss.','muted'));daily.addStretch()
 def general_controls(self,general):
  row=QHBoxLayout();row.setSpacing(12)
  f,c=card('Appearance & display');self.theme=combo({'dark':'Dark','light':'Light'},self.host.settings.theme);self.theme.currentIndexChanged.connect(lambda _:self.host.change('theme',self.theme.currentData()));c.addWidget(plain('Theme'));c.addWidget(self.theme)
  self.monitor=combo(self.host.monitors(),self.host.settings.monitor);self.monitor.currentIndexChanged.connect(lambda _:self.host.change('monitor',self.monitor.currentData()));c.addWidget(plain('Display for next performance'));c.addWidget(self.monitor)
  c.addStretch();row.addWidget(f,1)
  f,c=card('Desktop integration');self.autostart=QCheckBox('Start at Windows sign-in' if platform_api.capabilities.startup else 'Automatic login launch (unavailable)');self.autostart.setEnabled(platform_api.capabilities.startup);self.autostart.setChecked(startup_enabled());self.autostart.toggled.connect(self.host.toggle_startup);c.addWidget(self.autostart)
  self.quick_hotkey=QCheckBox('Enable global quick-task shortcut');self.quick_hotkey.setChecked(self.host.settings.quick_hotkey);self.quick_hotkey.setEnabled(platform_api.capabilities.hotkey);self.quick_hotkey.toggled.connect(lambda val:self.host.change('quick_hotkey',val));c.addWidget(self.quick_hotkey)
  mod,key=hotkey_parts(self.host.settings.hotkey_chord);self.hotkey_mod=combo({k:k for k in HOTKEY_MODIFIERS},mod);self.hotkey_key=combo({k:k for k in HOTKEY_KEYS},key);r=QHBoxLayout();r.addWidget(self.hotkey_mod,1);r.addWidget(self.hotkey_key);c.addLayout(r)
  for w in (self.hotkey_mod,self.hotkey_key):w.setEnabled(platform_api.capabilities.hotkey);w.currentIndexChanged.connect(lambda _:self.host.change('hotkey_chord',self.hotkey_mod.currentData()+'+'+self.hotkey_key.currentData()))
  self.hotkey_status=plain('Checking shortcut…','smallMuted');c.addWidget(self.hotkey_status);c.addWidget(plain('Quick add remains available from the tray.' if platform_api.capabilities.hotkey else 'Quick add is available from the dashboard and menu bar. Add the app manually to macOS Login Items. Use Do not disturb in full-screen apps.','smallMuted'));c.addStretch();row.addWidget(f,1);general.addLayout(row);general.addStretch()
 def change_trigger(self,event,key,value):
  allowed=MORNING_TRIGGERS if event=='morning' else EVENING_TRIGGERS
  if key not in allowed:return
  selected=set(getattr(self.host.settings,event+'_triggers'))
  if value:selected.add(key)
  else:selected.discard(key)
  self.host.change(event+'_triggers',[k for k in allowed if k in selected])
 def diagnostics(self):
  v=self.page('Diagnostics','Local diagnostics for the desktop integration.');f,c=card('Runtime status');c.addWidget(self.status2);c.addWidget(plain('Data folder: '+str(self.host.data),'muted'));c.addWidget(plain('Log: quipmigo.log · no screen capture or keystroke logging','muted'));c.addWidget(button('Stop current performance',self.host.stop));v.addWidget(f);f,c=card('Verification scope','Windows transparency, click-through, multi-monitor DPI, tray behaviour and GPU performance require local acceptance testing. Task storage is local SQLite. Automatic reminder scheduling is enabled; session notifications and idle detection need Windows acceptance.');v.addWidget(f);v.addStretch()
 def nativeEvent(self,eventType,message):
  # Use a concrete widget override, not QAbstractNativeEventFilter.
  return dispatch_native_event(self.host,eventType,message) if hasattr(self,"host") else (False,0)
 def closeEvent(self,event):
  if self.host.tray_available and not self.host.quitting:event.ignore();self.hide()
  else:event.accept();self.host.quit()

class Host:
 def __init__(self,app,data,cpu=False,safe=False):
  self.simulation=platform_api if getattr(platform_api,"simulated",False) else None;self.app=app;self.data=data;self.cpu=cpu;self.safe=safe;self.tasks=TaskStore(data/'tasks.sqlite3');self.hydration=HydrationStore(self.tasks);self.water_receipt=None;self.water_amount=250;self.water_logged=False;self.water_milestone=0;self.celebration=None;self.reviews=ReviewStore(self.tasks);self.comedy=DesktopComedy(ROOT/'assets/desktop_overlay.html',data/'comedy-history.json');self.main_joke=None;self.reaction_joke=None;self.rotation=PerformanceRotation(data/'performance-history.json');self.deadline_rows=[];self.deadline_day=None;self.deadline_retry_after=0;self.scheduler=Scheduler();self.scheduled=None;self.after_performance=None;self.followup_scheduled=False;self.shown_recorded=False;self.review_dialog=None;self._defer_lock_until=0;self.task_dialog=None;self.plan_dialog=None;self.settings=Settings.load(data/'settings.json');self.icon=icon();self.app.setWindowIcon(self.icon);self.quitting=False;self.busy=False;self.ready=False;self.generation=0;self.overlay=None;self.profile=None;self.policy=None;self.screen=None;self.area=None;self.popup_key=None;self.poll_pending=False;self.started=0;self.talk_since=None;self.last_full_check=0;self.backend='Not loaded';self.payload=None;self.fallback=False;self.responding=False;self.phase="loading";self.phase_since=0;self.last_snapshot=0;self.seen_active=False;self.tray_available=not self.simulation and QSystemTrayIcon.isSystemTrayAvailable()
  if platform_api.capabilities.name=="macOS" and not (data/"settings.json").exists():
   self.settings.morning_triggers=["time","startup","resume"];self.settings.evening_triggers=["time"]
  self.reclaim_timer=QTimer();self.reclaim_timer.setSingleShot(True);self.reclaim_timer.setInterval(90000);self.reclaim_timer.timeout.connect(self.reclaim_overlay);self.timer=QTimer();self.timer.setInterval(200);self.timer.timeout.connect(self.poll);self.popup=ReminderPopup(self);self.dashboard=Dashboard(self);self.dashboard.task_page.refresh();self.tray=None;self.tray_hover=None;self.dnd_action=None;self.quick_action=None;self.last_idle=None;self.last_blocked=False
  if self.tray_available:
   self.tray=QSystemTrayIcon(self.icon,app);self.tray.setToolTip('Quipmigo · running in background');self.menu=QMenu();self.menu.aboutToShow.connect(lambda:self.refresh_reminders())
   self.menu.addAction('Open dashboard',self.show_dashboard);self.quick_action=self.menu.addAction('Quick add task',self.quick_task);self.menu.addAction('Today’s priorities',self.choose_plan)
   self.menu.addSeparator();self.menu.addAction('Review now',self.manual_review)
   if platform_api.capabilities.lock:self.menu.addAction('Review && lock',self.review_and_lock)
   self.menu.addSeparator();self.dnd_action=QAction('Do not disturb',self.menu);self.dnd_action.setCheckable(True);self.dnd_action.setChecked(self.settings.dnd);self.dnd_action.toggled.connect(lambda x:self.change('dnd',x));self.menu.addAction(self.dnd_action)
   self.stop_action=self.menu.addAction('Stop performance',self.stop);self.stop_action.setVisible(False);self.menu.addAction('Exit Quipmigo',self.quit);self.tray.setContextMenu(self.menu);self.tray.activated.connect(lambda reason:self.show_dashboard() if reason==QSystemTrayIcon.ActivationReason.DoubleClick else None);self.tray.show();self.tray_hover=TrayHover(self.tray,self.menu,app,enabled=not self.safe)

  if platform_api.capabilities.name=="macOS":
   self.local_hotkey=QShortcut(QKeySequence("Ctrl+Alt+T"),self.dashboard);self.local_hotkey.activated.connect(self.quick_task)
  self.hotkey=QuickHotkey(self.dashboard,self.quick_task,self.settings.quick_hotkey and not self.safe,self.settings.hotkey_chord);self.apply_theme();self.status('Running in background' if self.tray_available else 'System tray unavailable — dashboard mode');
  if platform_api.capabilities.hotkey and self.settings.quick_hotkey and not self.hotkey.registered:self.status('Quick task shortcut unavailable — use tray menu')
  app.screenRemoved.connect(lambda *_:self.stop() if self.busy or self.celebration else None)
  self.session_events=SessionEvents(self.dashboard,self.session_changed,enabled=not self.safe);self.schedule_timer=QTimer();self.schedule_timer.setInterval(5000);self.schedule_timer.timeout.connect(self.schedule_tick);self.schedule_timer.start()
  local=self.local_now();self.scheduler.observe_session(local);self.last_schedule_day=local.date().isoformat();self.refresh_hotkey();self.refresh_reminders()
  if platform_api.capabilities.name=='macOS' and not self.safe:
   try:self.release_deferred_reviews()
   except ERRORS:log.exception('Could not restore deferred reviews')
   self.refresh_reminders()
  if self.safe:self.status("Safe mode: native shortcut/session events and custom tray hover disabled")
 def local_now(self):return self.simulation.clock.now() if self.simulation else datetime.now()
 def schedule_now(self):return self.simulation.clock.monotonic() if self.simulation else time.monotonic()
 def simulate_event(self,event):
  if not self.simulation:raise RuntimeError('Simulation only')
  if event=='startup':
   self.session_events.asleep=self.session_events.display_asleep=self.session_events.session_inactive=False
   self.scheduler.session(False,self.local_now());self.scheduler.unlock_at=None;self.scheduler.unlock_pending=False
   self.scheduler.startup_at=self.local_now();self.scheduler.resume_at=None;self.release_deferred_reviews()
  else:self.simulation.emit(self.session_events,event)
  self.schedule_tick()
 def simulate_advance(self,minutes):
  if not self.simulation:raise RuntimeError('Simulation only')
  # Do not skip active-time safeguards or advance past an open reminder.
  self.schedule_tick()
  for _ in range(minutes*12):
   if self.busy or self.task_dialog or self.plan_dialog or self.review_dialog:break
   self.simulation.clock.advance(5);self.schedule_tick()
 def monitors(self):return {'cursor':'Display under cursor','primary':'Primary display',**{'screen:'+s.name():s.name() for s in self.app.screens()}}
 def choose_screen(self):
  v=self.settings.monitor
  if v=='primary':return self.app.primaryScreen()
  if v.startswith('screen:'):
   for s in self.app.screens():
    if s.name()==v[7:]:return s
  return self.app.screenAt(QCursor.pos()) or self.app.primaryScreen()
 def apply_theme(self):
  s=style(self.settings.theme);self.dashboard.setStyleSheet(s);self.popup.setStyleSheet(s)
  if self.tray_available:self.menu.setStyleSheet(s)
  if self.tray_hover:self.tray_hover.set_style(s)
 def change(self,key,value):
  if getattr(self.settings,key)==value:return
  setattr(self.settings,key,value)
  try:self.settings.save(self.data/'settings.json')
  except OSError as e:log.error('Settings save failed: %s',e);self.status('Settings could not be saved')
  if key=='character':self.dashboard.update_character_controls()
  if key=='theme':self.apply_theme();self.dashboard.task_page.refresh()
  if key in ('quick_hotkey','hotkey_chord'):
   self.hotkey.configure(self.settings.hotkey_chord,self.settings.quick_hotkey and not self.safe);self.refresh_hotkey()
  if key in self.dashboard.reminder_checks:
   widget=self.dashboard.reminder_checks[key]
   if widget.isChecked()!=value:widget.blockSignals(True);widget.setChecked(value);widget.blockSignals(False)
   if not value and self.scheduled and self.scheduled.event==key.removesuffix('_enabled'):self.stop()
  if key=='water_celebrations' and not value and self.celebration:self.celebration.close()
  if key=='dnd':
   for widget in (self.dashboard.dnd,self.dnd_action):
    if widget is not None and widget.isChecked()!=value:widget.blockSignals(True);widget.setChecked(value);widget.blockSignals(False)
   if value:self.stop();self.status('Do not disturb enabled')
   else:self.status('Ready')
  self.refresh_reminders()
 def refresh_hotkey(self):
  chord=self.settings.hotkey_chord
  label=chord+' — safe mode (native shortcut disabled)' if self.safe else chord+' — registered' if self.hotkey.registered else chord+' — disabled' if not self.settings.quick_hotkey else chord+' — unavailable; use tray menu or change shortcut'
  self.dashboard.hotkey_status.setText(label if platform_api.capabilities.hotkey else "Global shortcut unavailable; use menu bar or focused Ctrl+Alt+T");name='Quick add task ('+chord+')' if self.hotkey.registered else 'Quick add task';self.dashboard.quick_button.setText('Quick add');self.dashboard.quick_button.setToolTip(name)
  if self.quick_action:self.quick_action.setText(name)
 def reset_timer(self,event):
  if self.scheduled and self.scheduled.event==event:self.stop()
  self.scheduler.reset_timer(event);self.refresh_reminders()
 def refresh_reminders(self,db=None,local=None):
  if self.quitting:return
  local=local or self.local_now()
  try:
   db=db if db is not None else self.reviews.overview(local.date().isoformat())
   rows=overview(self.scheduler,self.settings,local,self.last_idle,db,self.last_blocked or self.settings.dnd,self.schedule_now())
   water=self.hydration.summary(local.date().isoformat())
   total=water['total_ml'];self.dashboard.water_art.configure('water',total);self.dashboard.water_amount_label.setText(liters(total)+' L');self.dashboard.water_ml_label.setText(f'{total:,} mL recorded');self.dashboard.water_total.setText(f"{water['entries']} serving(s) · {self.settings.water_serving_ml} mL/Done");self.dashboard.water_log.setText(f'Log {self.settings.water_serving_ml} mL');self.dashboard.water_undo.setEnabled(water['entries']>0)
   self.dashboard.reminder_water_total.setText(liters(total)+' L · '+f'{total:,} mL');self.dashboard.reminder_water_log.setText(f'Log {self.settings.water_serving_ml} mL');self.dashboard.reminder_water_undo.setEnabled(water['entries']>0)
   if self.review_dialog:
    review_water=self.hydration.summary(self.review_dialog.for_day)['total_ml'];self.review_dialog.water_total_label.setText('Water logged on this day: '+water_label(review_water))
   for event,row in rows.items():
    self.dashboard.reminder_rows[event].update_row(row);self.dashboard.reminder_page_rows[event].update_row(row)
   if self.simulation:self.dashboard.simulation_status(rows,local)
   if self.tray:
    self.stop_action.setVisible(self.busy)
    if self.tray_hover:self.tray_hover.update_rows(rows,self.settings.theme,tray_text(rows))
    else:self.tray.setToolTip(tray_text(rows))
  except ERRORS:log.exception('Reminder overview unavailable')
 def log_water(self,checked=False):
  try:
   result=self.hydration.record_with_milestone(self.settings.water_serving_ml)
   self.refresh_reminders()
   self.show_water_celebration(result.milestone_ml)
  except ERRORS:log.exception('Water log failed');self.status('Water could not be saved')
 def show_water_celebration(self,ml):
  if not ml or self.quitting or self.scheduler.locked or not self.settings.water_celebrations or blocked(self.settings,self.busy,fullscreen_active()) or self.celebration:return
  if self.plan_dialog or self.review_dialog or self.task_dialog:return
  screen=self.choose_screen()
  if screen is None:return
  self.celebration=WaterCelebration(screen,ml);self.celebration.destroyed.connect(self.celebration_closed);self.celebration.show()
 def celebration_closed(self,*_):self.celebration=None
 def undo_water(self,checked=False):
  if QMessageBox.question(self.dashboard,'Undo water log','Remove your most recent water entry for today?')!=QMessageBox.StandardButton.Yes:return
  try:self.hydration.undo_last();self.refresh_reminders()
  except ERRORS:log.exception('Undo water log failed');self.status('Water entry could not be removed')
 def record_reminder_shown(self):
  if self.payload and self.payload.get('duo_context')=='deadline' and not self.shown_recorded:
   self.shown_recorded=True;self.mark_deadlines_shown()
  if self.scheduled and not self.shown_recorded:
   self.shown_recorded=True
   try:self.reviews.record_shown(self.scheduled.event)
   except ERRORS:log.exception('Could not save last reminder timestamp')
   if self.scheduled.event=='morning':
    self.mark_deadlines_shown()
   self.refresh_reminders()
 def mark_deadlines_shown(self):
  if not self.deadline_rows:return
  try:self.tasks.mark_deadlines_shown(self.deadline_rows,self.deadline_day)
  except ERRORS:
   self.deadline_retry_after=time.monotonic()+600
   log.exception('Could not persist deadline notice')
 def toggle_startup(self,value):
  try:set_startup(value);self.status('Windows startup enabled' if value else 'Windows startup disabled')
  except OSError as e:
   log.error('Startup setting failed: %s',e);self.dashboard.autostart.blockSignals(True);self.dashboard.autostart.setChecked(startup_enabled());self.dashboard.autostart.blockSignals(False);self.status('Could not update Windows startup')
 def show_dashboard(self):self.dashboard.showNormal();self.dashboard.raise_();self.dashboard.activateWindow();self.dashboard.task_page.refresh();self.refresh_reminders()
 def quick_task(self,checked=False,task=None,project_id=None):
  if self.task_dialog is not None:self.task_dialog.raise_();self.task_dialog.activateWindow();return
  d=TaskDialog(self.tasks,task,self.dashboard if self.dashboard.isVisible() else None,project_id=project_id);self.task_dialog=d;d.setStyleSheet(style(self.settings.theme));d.finished.connect(lambda *_:self.task_closed());d.show();d.raise_();d.activateWindow()
 def task_closed(self):
  d=self.task_dialog;self.task_dialog=None;self.dashboard.task_page.refresh()
  if d:d.deleteLater()
 def skip_daily(self,item):
  try:self.reviews.skip(item.event,item.date)
  except ERRORS:log.exception('Could not persist skipped daily reminder');self.status('Could not save skipped reminder')
 def choose_plan(self,checked=False,for_day=None,scheduled=False):
  if self.plan_dialog is not None:self.plan_dialog.raise_();self.plan_dialog.activateWindow();return
  try:d=PlanDialog(self.tasks,self.dashboard if self.dashboard.isVisible() else None,for_day=for_day)
  except ERRORS as e:failure(self.dashboard if self.dashboard.isVisible() else None,e);return
  self.plan_dialog=d;d.setStyleSheet(style(self.settings.theme));d.finished.connect(lambda result:self.plan_closed(result,scheduled));d.show();d.raise_();d.activateWindow()
 def plan_closed(self,result,scheduled=False):
  d=self.plan_dialog
  if d and scheduled and not self.quitting and result==0:self.skip_daily(Reminder('morning',d.for_day))
  if d and not self.quitting and result==PlanDialog.SNOOZE:self.scheduler.retry[Reminder('morning',d.for_day)]=self.schedule_now()+self.settings.snooze_minutes*60
  self.plan_dialog=None;self.dashboard.task_page.refresh();self.refresh_reminders()
  if d:d.deleteLater()
 def manual_review(self,checked=False):
  try:
   if self.scheduled and self.scheduled.event=='evening':self.stop()
   self.open_review(self.local_now().date().isoformat())
  except ERRORS as e:failure(self.dashboard if self.dashboard.isVisible() else None,e)
 def open_review(self,for_day,scheduled=False,lock_after=False):
  if self.review_dialog is not None:self.review_dialog.raise_();self.review_dialog.activateWindow();return
  try:
   if scheduled:
    today=self.local_now().date().isoformat()
    if for_day!=today or self.reviews.pending(today)!=today:return
   self.reviews.request(for_day,'manual');d=ReviewDialog(self.reviews,for_day,self.dashboard if self.dashboard.isVisible() else None,lock_after=lock_after)
  except ERRORS as e:failure(self.dashboard if self.dashboard.isVisible() else None,e);return
  self.review_dialog=d;d.setStyleSheet(style(self.settings.theme));d.finished.connect(lambda result:self.review_closed(result,scheduled,lock_after));d.show();d.raise_();d.activateWindow()
 def review_closed(self,result,scheduled=False,lock_after=False):
  d=self.review_dialog;should_lock=False;defer_lock=False
  if d and not self.quitting:
   item=Reminder('evening',d.for_day)
   try:
    if result==ReviewDialog.NEXT_EXIT:
     self.reviews.defer(d.for_day);defer_lock=True;should_lock=lock_after
    elif result==ReviewDialog.SNOOZE:
     self.scheduler.retry[item]=self.schedule_now()+self.settings.snooze_minutes*60;should_lock=lock_after
    elif result==1:should_lock=lock_after
    elif result==0 and not lock_after and not d.saved:self.skip_daily(item)
    elif result==0 and lock_after:self.scheduler.retry[item]=self.schedule_now()+self.settings.snooze_minutes*60
   except ERRORS:log.exception('Could not store review response');self.status('Review response could not be saved; not locking')
  self.review_dialog=None;self.dashboard.task_page.refresh();self.refresh_reminders()
  if d:d.deleteLater()
  if should_lock:self.request_lock(defer_lock)
 def release_deferred_reviews(self):
  for date in self.reviews.release_deferred():self.scheduler.retry.pop(Reminder('evening',date),None)
 def request_lock(self,defer_current_lock=False):
  # Never intercept Win+L. This is the explicit Quipmigo action only.
  self._defer_lock_until=time.monotonic()+30 if defer_current_lock else 0
  if not lock_workstation():
   self._defer_lock_until=0;self.status('Windows lock could not be requested')
   if self.tray:self.tray.showMessage('Quipmigo','Windows lock could not be requested.')
 def review_and_lock(self,checked=False):
  if not platform_api.capabilities.lock:self.status("System lock action unavailable on this platform");return
  if self.task_dialog or self.plan_dialog or self.review_dialog:
   self.status('Close the current dialog before starting Review & lock');return
  self.stop()
  local=self.local_now()
  try:
   if self.settings.evening_enabled:
    self.release_deferred_reviews()
    if self.scheduler.should_review(local,'lock',self.settings):self.reviews.request(local.date().isoformat(),'lock')
    target=self.reviews.pending(local.date().isoformat())
    if target:self.open_review(target,lock_after=True);return
   self.request_lock()
  except ERRORS:log.exception('Review & lock failed');self.status('Could not prepare evening review; Windows was not locked')
 def queue_session_review(self,local,kind):
  if self.scheduler.should_review(local,kind,self.settings):
   try:self.reviews.request(local.date().isoformat(),kind)
   except ERRORS:log.exception('Could not persist pending session review')
 def session_changed(self,kind):
  local=self.local_now()
  # Normal Windows lock/end-session cannot be delayed by this application.
  # A review deferred immediately before Quipmigo's own lock waits for a
  # subsequent exit, not the lock just requested by the same button.
  if kind in EVENING_SESSION_TRIGGERS:
   suppress=kind=='lock' and time.monotonic()<self._defer_lock_until
   self._defer_lock_until=0
   if not suppress:
    try:self.release_deferred_reviews()
    except ERRORS:log.exception('Unable to release deferred reviews')
   self.queue_session_review(local,kind)
  if kind=='lock' or (kind=='suspend' and platform_api.capabilities.name=='macOS'):
   self.scheduler.session(True,local);self.stop();self.refresh_reminders();return
  if kind=='unlock':
   self._defer_lock_until=0;self.scheduler.session(False,local);self.scheduler.locked=bool(getattr(getattr(self,'session_events',None),"suspended",False));self.scheduler.observe_session(local);self.refresh_reminders();return
  if kind=='resume':
   self.scheduler.resumed(local)
   if platform_api.capabilities.name=="macOS":self.scheduler.locked=bool(getattr(getattr(self,'session_events',None),'suspended',False))
   self.refresh_reminders();return
 def schedule_tick(self):
  if self.quitting:return
  local=self.local_now();date=local.date().isoformat()
  try:
   if date!=self.last_schedule_day:self.last_schedule_day=date;self.dashboard.task_page.refresh()
   blocked_now=bool(self.busy or self.celebration or self.task_dialog or self.plan_dialog or self.review_dialog or self.after_performance or blocked(self.settings,False,fullscreen_active()))
   idle=idle_seconds();self.last_idle=idle;self.last_blocked=blocked_now
   # One lightweight transaction reads actual plan, review and last-shown metadata.
   self.scheduler.observe_session(local)
   db=self.reviews.overview(date)
   reason=self.scheduler.evening_active_reason(local,self.settings)
   if reason and not db['review_requested'] and not db['evening_skipped'] and not self.scheduler.locked and idle is not None and idle<300:
    self.reviews.request(date,reason);db=self.reviews.overview(date)
   item=self.scheduler.tick(self.schedule_now(),local,idle,self.settings,db['plan_saved'],db['pending_review'],blocked_now,morning_skipped=db['morning_skipped'])
   if item:
    if self.start(item.event,scheduled=item):self.scheduler.started(item)
   elif not blocked_now and not self.scheduler.locked and idle is not None and idle<300 and time.monotonic()>=self.deadline_retry_after:
    # The morning card already covers its due tasks. If the morning workflow
    # is handled/disabled or new deadlines are added later, show one native
    # alert per task/due-date/local day. No duplicate popup after morning.
    if db['plan_saved'] or db['morning_skipped'] or not self.settings.morning_enabled or not self.scheduler.morning_armed(local,self.settings):
     deadlines=self.tasks.due_soon(date,unseen=True)
     if deadlines:self.start_deadlines(deadlines,date)
   self.refresh_reminders(db,local)
  except ERRORS:log.exception('Reminder scheduler failed')
 def status(self,text):
  self.dashboard.status.setText(text);self.dashboard.status2.setText(text+'\nRenderer: '+self.backend);self.dashboard.backend.setText('Renderer: '+self.backend)
  # Countdown tooltip is refreshed by the scheduler, not overwritten by animation status.
  log.info('%s',text)
 def reclaim_overlay(self):
  if self.busy or not self.overlay:return
  old=self.overlay;self.overlay=None;self.ready=False;old.loaded.disconnect(self.loaded);old.failed.disconnect(self.renderer_failed);old.close();old.deleteLater();self.backend='Released while idle';self.dashboard.backend.setText('Renderer: '+self.backend)
 def ensure_overlay(self):
  self.reclaim_timer.stop()
  if self.overlay:return
  if self.profile is None:
   self.profile=QWebEngineProfile('QuipmigoLocal',self.app);self.profile.setPersistentStoragePath(str(self.data/'web-storage'));self.profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.NoCache);self.profile.downloadRequested.connect(lambda request:request.cancel());self.policy=LocalOnly(ROOT/'assets/desktop_overlay.html',self.profile);self.profile.setUrlRequestInterceptor(self.policy)
  self.overlay=Overlay(self.profile,self.policy,self.cpu);self.overlay.loaded.connect(self.loaded);self.overlay.failed.connect(self.renderer_failed);self.ready=False
 def start_deadlines(self,rows,for_day):
  if not rows:return False
  return self.start('entertainment',duo_context='deadline',deadline_data=(rows,for_day))
 def task_completed_animation(self):
  return self.start('entertainment',duo_context='celebration')
 def preview_skill(self):
  return self.start('entertainment',skill_preview=True)
 def start(self,event,scheduled=None,grogu_preview=None,duo_preview=None,duo_context=None,deadline_data=None,skill_preview=False):
  reason=blocked(self.settings,bool(self.busy or self.celebration),fullscreen_active())
  if reason:self.status(reason);return False
  if not verify_runtime(ROOT):self.status('Renderer integrity check failed — re-extract the release');return False
  self.screen=self.choose_screen()
  if self.screen is None:self.status('No screen available');return False
  self.deadline_day=(scheduled.date if scheduled else datetime.now().date().isoformat()) if event=='morning' else None
  self.deadline_rows=self.tasks.due_soon(self.deadline_day) if event=='morning' else []
  if deadline_data:self.deadline_rows,self.deadline_day=deadline_data
  self.water_logged=False;self.water_milestone=0;self.water_amount=self.settings.water_serving_ml;self.water_receipt=uuid4().hex if event=='water' else None
  context=duo_context or event;character=self.rotation.character(self.settings.character,context)
  payload=self.settings.request(event);payload.update(character=character,duo_context=duo_context,skill_preview=skill_preview,grogu_preview=None)
  payload['speed']=self.rotation.speed(self.settings.speed)
  presentation=context
  if character=='spider':
   payload['entrance']=self.rotation.spider(self.settings.entrance if self.settings.character=='spider' else 'random',SKILLS)
  elif character=='grogu':
   selected=self.settings.grogu_skill if self.settings.character=='grogu' else 'auto'
   clip=grogu_preview if grogu_preview is not None else self.rotation.grogu(selected,context)
   payload['grogu_preview']=clip
   if event=='entertainment' and not duo_context:presentation=GROGU_CONTEXT.get(clip,'entertainment')
  elif character=='duo':
   selected=self.settings.duo_skill if self.settings.character=='duo' else 'auto'
   if duo_preview in SCENES:scene=duo_preview
   elif skill_preview and selected in SCENES:scene=selected
   else:scene=self.rotation.duo(context,selected)
   payload['duo_scene']=scene
   if event=='entertainment' and not duo_context:presentation=SCENES[scene]['group']
  # An entertainment action with a typed scene is still a preview, not an
  # actual water log, daily review, deadline acknowledgement or task completion.
  if event=='entertainment' and not duo_context:payload['skill_preview']=True
  payload['presentation_event']=presentation
  joke_event={'deadline':'entertainment','celebration':'done'}.get(presentation,presentation)
  self.main_joke=self.comedy.pick(joke_event,self.settings.language,self.settings.humour,category='deadlines' if presentation=='deadline' else None)
  if self.main_joke.get('neutral') and presentation=='deadline':self.main_joke['text']='Check your upcoming due dates.' if self.main_joke['language']=='en' else 'Aane wali deadlines check kar lo.'
  self.reaction_joke=None
  payload['joke_id']=self.main_joke['id'];payload['joke_text']=self.main_joke['text'];payload['language']=self.main_joke['language'];payload['humour']=self.main_joke['level']
  if character=='duo' and not self.main_joke.get('neutral'):
   payload['joke_text']=duo_dialogue(presentation,self.main_joke['text'],payload['language'],payload['duo_scene'])
  self.area=self.screen.availableGeometry();self.generation+=1;gen=self.generation;self.busy=True;self.seen_active=False;self.started=time.monotonic();self.last_snapshot=self.started;self.phase_since=self.started;self.phase="loading";self.fallback=False;self.responding=False;self.talk_since=None;self.popup_key=None;self.payload=payload;self.scheduled=scheduled;self.shown_recorded=False;self.status('Starting '+TITLES[presentation]);self.ensure_overlay();self.overlay.setGeometry(self.area);self.overlay.show();self.overlay.raise_();self.timer.start()
  if self.ready:QTimer.singleShot(120,lambda:self.begin(gen))
  else:self.overlay.load()
  return True
 def presentation_snapshot(self,s):
  # UI and displayed text belong to the host, never to a character renderer.
  s=dict(s);s['event']=self.payload.get('presentation_event',self.payload['event'])
  if s['mode']=='talk':
   s['title']=TITLES[s['event']];s['line']=self.payload['joke_text']
  elif s['mode']=='reaction' and self.reaction_joke:
   s['line']=self.reaction_joke['text']
  return s
 def loaded(self,ok):
  if not self.busy:return
  if not ok:self.renderer_failed('Local renderer could not load.');return
  gen=self.generation;self.overlay.js('typeof window.dexDesktop === "object"',lambda ok:self.bridge_ready(gen,ok))
 def bridge_ready(self,gen,ok):
  if not self.busy or gen!=self.generation:return
  if not ok:self.renderer_failed('Renderer initialization failed; see quipmigo.log. Try --cpu.');return
  self.ready=True;self.last_snapshot=time.monotonic();QTimer.singleShot(120,lambda:self.begin(gen))
 def begin(self,gen):
  if not self.busy or gen!=self.generation:return
  self.overlay.js('window.dexDesktop.start('+json.dumps(self.payload)+')',lambda ok:self.begin_result(gen,ok))
 def begin_result(self,gen,ok):
  if self.busy and gen==self.generation and not ok:
   if self.payload.get('character') in ('grogu','duo'):self.native_fallback('Character renderer unavailable')
   else:self.renderer_failed('Renderer rejected the performance.')
  elif self.busy and gen==self.generation:self.started=time.monotonic();self.last_snapshot=self.started;self.status('Performing '+EVENTS[self.payload['event']])
 def poll(self):
  if not self.busy:return
  now=time.monotonic()
  if self.fallback:
   if self.screen is None or self.screen not in self.app.screens() or self.screen.availableGeometry()!=self.area:self.stop();return
   if self.settings.fullscreen and now-self.last_full_check>1:
    self.last_full_check=now
    if fullscreen_active():self.stop();return
   if self.payload.get('duo_context')=='celebration' and self.talk_since is not None and now-self.talk_since>=3:self.respond('done');return
   if self.payload.get('event')!='evening' and response_expired(now,self.talk_since,self.settings.response_timeout):self.respond('dismiss')
   return
  reason=recovery_reason(now,self.started,self.last_snapshot,self.phase,self.phase_since,self.payload.get('speed',self.settings.speed))
  if reason:
   if self.responding or self.phase in ('reaction','exit'):self.renderer_failed(reason)
   else:self.native_fallback(reason)
   return
  if self.screen is None or self.screen not in self.app.screens() or self.screen.availableGeometry()!=self.area:self.stop();self.status('Display changed — preview stopped');return
  if self.settings.fullscreen and now-self.last_full_check>1:
   self.last_full_check=now
   if fullscreen_active():self.stop();self.status('Full-screen app detected — preview stopped');return
  if not self.ready or self.poll_pending:return
  self.poll_pending=True;gen=self.generation;code='JSON.stringify(window.dexDesktop.snapshot())'
  if self.payload.get('character') in ('grogu','duo'):
   cursor=QCursor.pos();x=(cursor.x()-self.area.x())/max(1,self.area.width());y=(cursor.y()-self.area.y())/max(1,self.area.height())
   code=f'window.dexDesktop.pointer({x:.4f},{y:.4f});'+code
  self.overlay.js(code,lambda s:self.snapshot(gen,s))
 def snapshot(self,gen,s):
  if gen!=self.generation:return
  self.poll_pending=False
  if not self.busy or self.fallback:return
  s=decode_snapshot(s)
  if s is None:return
  self.last_snapshot=time.monotonic()
  self.backend=str(s.get('backend','Unknown'));mode=s.get('mode');self.dashboard.backend.setText('Renderer: '+self.backend)
  if self.responding and mode=='talk':return
  if mode!=self.phase:self.phase=mode;self.phase_since=time.monotonic()
  # A brief ready state can appear before start callback, do not mistake it for a completed scene.
  if mode=='ready':
   if self.seen_active:
    if self.responding:self.finish()
    else:self.native_fallback('Animation ended before reminder response')
   return
  self.seen_active=True
  if mode=='talk':
   if self.payload.get('duo_context')=='celebration' and self.talk_since is not None and time.monotonic()-self.talk_since>=3:self.respond('done');return
   if self.payload.get('event')!='evening' and response_expired(time.monotonic(),self.talk_since,self.settings.response_timeout):self.respond('dismiss');return
  else:self.talk_since=None
  s=self.presentation_snapshot(s)
  if mode=='talk' and not s.get('line'):
   self.native_fallback('Renderer did not supply dialogue');return
  if (mode=='talk' or s.get('dialog') and mode=='reaction'):
   k=(mode,s.get('title'),s.get('line'))
   if self.popup_key!=k:
    self.popup_key=k;self.popup.update_content(s,self.area)
    if mode=='talk' and self.talk_since is None:self.talk_since=time.monotonic()
    self.record_reminder_shown()
  elif self.popup.isVisible():self.popup.hide();self.popup_key=None
 def native_fallback(self,reason):
  log.warning('Native reminder fallback: %s',reason);self.generation+=1;self.poll_pending=False;self.ready=False
  if self.overlay:
   old=self.overlay;self.overlay=None;old.loaded.disconnect(self.loaded);old.failed.disconnect(self.renderer_failed);old.hide();old.close();old.deleteLater()
  self.fallback=True;self.backend='Native fallback';self.talk_since=None;self.status(reason+' — showing reminder without animation')
  self.popup.update_content(self.presentation_snapshot({'mode':'talk','root':{'x':.5,'y':.65}}),self.area);self.talk_since=time.monotonic();self.record_reminder_shown()
 def respond(self,action):
  explicit_water=action=='log_water' and self.payload and self.payload.get('event')=='water'
  if action=='log_water':
   if not explicit_water:return
   action='done'
  if self.busy and self.payload and (self.payload.get('event')=='deadline' or self.payload.get('duo_context')=='deadline'):
   if action in ('done','dismiss'):
    self.finish()
    if action=='done':
     self.dashboard.stack.setCurrentIndex(1);self.dashboard.task_page.focus_deadlines();self.show_dashboard()
   return
  if action=='defer' and self.busy and self.scheduled and self.scheduled.event=='evening' and not self.responding:
   try:self.reviews.defer(self.scheduled.date)
   except ERRORS:log.exception('Could not defer review');self.popup.hint.setText('Unable to defer. Please retry.');return
   self.scheduler.inflight=None;self.finish(False);return
  if self.busy and (self.ready or self.fallback) and not self.responding and action in ('done','snooze','dismiss'):
   # Record exactly once for an actual scheduled water reminder, before its
   # scheduler acknowledgement. Manual animation previews never alter intake.
   if action=='done' and self.water_receipt and (explicit_water or (self.scheduled and self.scheduled.event=='water')):
    try:
     result=self.hydration.record_with_milestone(self.water_amount,receipt=self.water_receipt);self.water_logged=True;self.water_milestone=max(self.water_milestone,result.milestone_ml);self.refresh_reminders()
    except ERRORS:
     log.exception('Water log failed');self.popup.hint.setText('Water could not be saved. Retry Done or Dismiss.');self.talk_since=time.monotonic();return
   self.responding=True;self.phase='responding';self.phase_since=time.monotonic()
   if self.scheduled and self.scheduler.inflight:
    item=self.scheduler.response(action,self.schedule_now(),self.settings.snooze_minutes)
    if item and item.event in ('morning','evening'):
     if action=='dismiss':self.skip_daily(item)
     elif action=='done':self.after_performance=item;self.followup_scheduled=True
   elif action=='done' and self.payload and self.payload['event'] in ('morning','evening'):self.after_performance=Reminder(self.payload['event'],datetime.now().date().isoformat());self.followup_scheduled=False
   if self.fallback:
    if self.water_logged and action=='done':
     self.popup.update_content({'mode':'reaction','event':'water','title':'Water recorded','line':f'+{self.water_amount} mL logged.','root':{'x':.5,'y':.65}},self.area)
     gen=self.generation;QTimer.singleShot(800,lambda:self.finish() if self.busy and self.generation==gen else None)
    else:self.finish()
    return
   reaction=self.comedy.pick(action,self.settings.language,self.settings.humour,source_event=self.payload['event']);self.reaction_joke=reaction
   gen=self.generation;self.overlay.js('window.dexDesktop.respond('+json.dumps(action)+','+json.dumps(reaction['id'])+','+json.dumps(reaction['text'])+','+json.dumps(bool(self.water_milestone))+')',lambda ok:self.response_result(gen,ok));self.popup.hide();self.popup_key=None
 def response_result(self,gen,ok):
  if self.busy and gen==self.generation and not ok:self.renderer_failed('Renderer could not complete response')
 def finish(self,allow_followup=True):
  self.timer.stop();self.busy=False;self.fallback=False;self.responding=False;self.seen_active=False;self.poll_pending=False;self.generation+=1;self.popup.hide();self.popup_key=None
  if self.overlay:self.overlay.js('window.dexDesktop && window.dexDesktop.stop()');self.overlay.hide();self.reclaim_timer.start()
  self.scheduler.interrupted(self.schedule_now());self.scheduled=None;self.deadline_rows=[];self.deadline_day=None;self.main_joke=None;self.water_receipt=None;self.water_logged=False
  item=self.after_performance;self.after_performance=None
  if item and allow_followup and not self.quitting and not self.scheduler.locked and not self.settings.dnd:
   if item.event=='morning':self.choose_plan(for_day=item.date,scheduled=self.followup_scheduled)
   else:self.open_review(item.date,scheduled=self.followup_scheduled)
  self.status('Ready · idle rendering stopped');self.refresh_reminders()
  milestone=self.water_milestone;self.water_milestone=0
  if allow_followup:self.show_water_celebration(milestone)
 def stop(self):
  if self.celebration:self.celebration.close()
  if self.busy:
   self.finish(False)
   if self.overlay:self.reclaim_overlay()
 def renderer_failed(self,reason):
  log.error('%s',reason);self.finish();self.ready=False
  if self.overlay:self.reclaim_overlay()
  self.reclaim_timer.stop();self.status(reason)
 def quit(self):
  if self.quitting:return
  self.quitting=True;self.reclaim_timer.stop();self.schedule_timer.stop();self.session_events.close();self.hotkey.close();self.stop();self.popup.hide();self.dashboard.hide()
  if self.task_dialog:self.task_dialog.reject()
  if self.plan_dialog:self.plan_dialog.reject()
  if self.review_dialog:self.review_dialog.reject()
  if self.tray_hover:self.tray_hover.close()
  if self.tray:self.tray.hide()
  if self.overlay:self.overlay.close();self.overlay.deleteLater();self.overlay=None
  # Flush deferred WebEngine page/widget deletion before the app-owned profile is destroyed.
  QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)
  self.app.quit()
