"""Qt Windows desktop host for the approved local 3D renderer."""
import json, logging, time, sys, sqlite3
from datetime import datetime
from pathlib import Path
from PySide6.QtCore import Qt, QUrl, QTimer, QLockFile, Signal
from PySide6.QtGui import QColor, QCursor, QIcon, QPixmap, QPainter, QFont, QAction
from PySide6.QtWidgets import (QApplication,QWidget,QMainWindow,QSystemTrayIcon,QMenu,QLabel,QPushButton,QComboBox,QCheckBox,QSpinBox,QVBoxLayout,QHBoxLayout,QGridLayout,QFrame,QStackedWidget,QMessageBox,QScrollArea,QWidgetAction)
from PySide6.QtWebEngineCore import QWebEnginePage,QWebEngineProfile,QWebEngineSettings,QWebEngineUrlRequestInterceptor
from PySide6.QtWebEngineWidgets import QWebEngineView
from .core import VERSION,ROOT,SKILLS,EVENTS,LANGUAGES,HUMOURS,SPEEDS,Settings,blocked,popup_position,HOTKEY_MODIFIERS,HOTKEY_KEYS,hotkey_parts,response_expired
from .windows import fullscreen_active,startup_enabled,set_startup
from .release import local_renderer_allowed,verify_runtime
from .recovery import decode_snapshot,recovery_reason,fallback_line
from tasks.store import TaskStore
from .tasks_ui import TaskPage, TaskDialog, PlanDialog, ReviewDialog, failure, ERRORS
from tasks.reminders import Scheduler, ReviewStore, Reminder
from .session import SessionEvents, idle_seconds
from .hotkey import QuickHotkey
from .reminder_status import overview, tray_text
from .polish import controls_style, ReminderCard, TraySummary, TimeoutControl, COLORS, accent
from .tray_hover import TrayHover
log=logging.getLogger('dexmate')
F=Qt.WindowType

def icon():
 branded=QIcon(str(ROOT/'assets/branding/dexmate.ico'))
 if not branded.isNull():return branded
 p=QPixmap(64,64);p.fill(Qt.GlobalColor.transparent);q=QPainter(p);q.setRenderHint(QPainter.RenderHint.Antialiasing);q.setBrush(QColor('#dc354f'));q.setPen(Qt.PenStyle.NoPen);q.drawRoundedRect(3,3,58,58,15,15);q.setPen(QColor('white'));q.setFont(QFont('Segoe UI',32,QFont.Weight.Bold));q.drawText(p.rect(),Qt.AlignmentFlag.AlignCenter,'D');q.end();return QIcon(p)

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
 dark=theme=='dark';bg='#10141e' if dark else '#edf1f7';panel='#1a2231' if dark else '#ffffff';control='#252f42' if dark else '#e6ebf3';edge='#374257' if dark else '#cbd4e1';fg='#f4f6fc' if dark else '#162338';muted='#9dacc3' if dark else '#51627b'
 return f'''QWidget{{font-family:'Segoe UI';font-size:13px;color:{fg};}} QMainWindow,QWidget#dashboard,QScrollArea,QScrollArea>QWidget>QWidget{{background:{bg};}} QFrame#card,QFrame#nav{{background:{panel};border:1px solid {edge};border-radius:14px;}} QLabel#title{{font-size:27px;font-weight:700;}} QLabel#sectionTitle{{font-size:17px;font-weight:650;}} QLabel#muted{{color:{muted};}} QLabel#accent{{color:{'#ff8b9a' if dark else '#ad2342'};font-weight:700;}} QLabel#joke{{font-size:16px;font-weight:500;}} QPushButton,QComboBox,QSpinBox,QLineEdit,QDateEdit{{background:{control};border:1px solid {edge};border-radius:8px;padding:9px 12px;min-height:17px;}} QPushButton:hover{{border:1px solid #e34b62;}} QPushButton:disabled{{color:{muted};}} QPushButton#primary{{background:#d6324f;color:white;border:1px solid #ed6077;font-weight:650;}} QPushButton#primary:hover{{background:#bc2843;}} QCheckBox{{spacing:9px;padding:5px;}} QComboBox QAbstractItemView{{background:{panel};color:{fg};selection-background-color:#a73350;selection-color:white;}} QTableWidget,QListWidget{{background:{panel};border:1px solid {edge};border-radius:8px;gridline-color:{edge};selection-background-color:#a73350;selection-color:white;}} QHeaderView::section{{background:{control};color:{fg};padding:8px;border:0;border-bottom:1px solid {edge};}} QDialog{{background:{bg};}} QMenu{{background:{panel};color:{fg};border:1px solid {edge};padding:5px;}} QMenu::item{{padding:8px 22px;}} QMenu::item:selected{{background:#a73350;color:white;}}''' + controls_style(theme)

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
  outer=QVBoxLayout(self);outer.setContentsMargins(0,0,0,0);self.panel=QFrame();self.panel.setObjectName('polishCard');outer.addWidget(self.panel);v=QVBoxLayout(self.panel);v.setContentsMargins(15,13,15,13);v.setSpacing(9);self.title=plain('WATER REMINDER','popupTitle');self.line=plain('','popupJoke');v.addWidget(self.title);v.addWidget(self.line);self.row=QWidget();r=QHBoxLayout(self.row);r.setContentsMargins(0,0,0,0);r.setSpacing(7)
  self.done=button('Done',lambda:self.host.respond('done'),True);self.snooze=button('Snooze',lambda:self.host.respond('snooze'));self.dismiss=button('Dismiss',lambda:self.host.respond('dismiss'))
  for b in (self.done,self.snooze,self.dismiss):b.setFocusPolicy(Qt.FocusPolicy.NoFocus);r.addWidget(b)
  v.addWidget(self.row);self.hint=plain('Reminder','smallMuted');v.addWidget(self.hint)
 def update_content(self,s,area):
  scheduled=self.host.scheduled
  event=s.get('event');event=event if event in COLORS else 'entertainment';c=accent(event,self.host.settings.theme);self.title.setStyleSheet(f'color:{c};');self.panel.setStyleSheet(f'QFrame#polishCard{{border:1px solid {c};border-radius:13px;}}');self.done.setText('Review tasks' if event=='evening' else 'Choose priorities' if event=='morning' else 'Done');self.done.setStyleSheet(f'background:{c};color:{"#101827" if self.host.settings.theme=="dark" else "white"};font-weight:700;')
  self.hint.setText((scheduled.date+' · Dismiss skips this reminder for that date') if scheduled and event in ('morning','evening') else ('Snooze: '+str(self.host.settings.snooze_minutes)+' active minutes') if scheduled else 'Preview · dismiss does not change daily status' if event in ('morning','evening') else 'Manual preview · timers unchanged')
  self.title.setText(COLORS[event][2]+'  '+str(s.get('title','')).upper());self.line.setText(str(s.get('line','')));self.row.setVisible(s['mode']=='talk');self.snooze.setEnabled(s.get('event')!='entertainment');self.adjustSize();root=s.get('root') or {'x':.5,'y':.65}
  # Position once per popup phase rather than jittering with every body gesture.
  self.move(*popup_position((area.x(),area.y(),area.width(),area.height()),(self.width(),self.height()),root));self.show();self.raise_()

class Dashboard(QMainWindow):
 def __init__(self,host):
  super().__init__();self.host=host;self.setWindowTitle(f'DexMate · {VERSION}');self.setWindowIcon(host.icon);self.resize(960,630);self.setMinimumSize(770,530)
  main=QWidget();main.setObjectName('dashboard');self.setCentralWidget(main);outer=QHBoxLayout(main);outer.setContentsMargins(17,17,17,17);outer.setSpacing(16)
  nav=QFrame();nav.setObjectName('nav');nav.setFixedWidth(185);nv=QVBoxLayout(nav);nv.setContentsMargins(14,20,14,16);nv.setSpacing(9);nv.addWidget(plain('DEXMATE','sectionTitle'));nv.addWidget(plain('Your desktop companion','muted'));nv.addSpacing(18);self.stack=QStackedWidget();outer.addWidget(nav);outer.addWidget(self.stack,1)
  for i,name in enumerate(['⌂  Overview','✓  Tasks','✦  Character & skills','⚙  Settings','◉  Diagnostics']):nv.addWidget(button(name,lambda checked=False,i=i:self.stack.setCurrentIndex(i)))
  nv.addStretch();nv.addWidget(plain('SPIDER-MAN  /  V'+VERSION,'accent'));nv.addWidget(button('Hide to tray',self.close));nv.addWidget(button('Exit DexMate',host.quit))
  self.status=plain('Ready','accent');self.backend=plain('Renderer not loaded','muted');self.status2=plain('No performance running','muted');self.home();self.tasks_page();self.character();self.settings_page();self.diagnostics();self.stack.currentChanged.connect(lambda i:self.task_page.refresh() if i in (0,1) else None);self.task_page.refresh()
 def page(self,title,subtitle):
  p=QWidget();v=QVBoxLayout(p);v.setContentsMargins(10,8,10,8);v.setSpacing(14);v.addWidget(plain(title,'title'));v.addWidget(plain(subtitle,'muted'));scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(QFrame.Shape.NoFrame);scroll.setWidget(p);self.stack.addWidget(scroll);return v
 def home(self):
  v=self.page('Your desktop, with a twist.','Spider-Man is ready to swing in, roast you and disappear.');f,c=card('Background companion','Tray-only startup · transparent 3D overlay · offline');c.addWidget(self.status);c.addWidget(self.backend);v.addWidget(f)
  f,c=card('Your tasks','Local task list and daily priorities');self.task_overview=plain('','sectionTitle');c.addWidget(self.task_overview);r=QHBoxLayout();r.addWidget(button('Open task list',lambda:self.stack.setCurrentIndex(1),True));self.quick_button=button('Quick add task ('+self.host.settings.hotkey_chord+')',self.host.quick_task);r.addWidget(self.quick_button);r.addWidget(button('Review before shutdown',self.host.manual_review));c.addLayout(r);v.addWidget(f)
  f,c=card('Upcoming reminders','Actual active-time counters · updates every 5 seconds · last automatic appearance (local time)');self.reminder_rows={};self.reminder_toggles={}
  for event in ('water','movement','morning','evening'):
   widget=ReminderCard(event,EVENTS[event],self.host);c.addWidget(widget);self.reminder_rows[event]=widget;self.reminder_toggles[event]=widget.toggle
  v.addWidget(f)
  f,c=card('Test a performance','Manual previews do not change reminder timers or task records.');g=QGridLayout();g.setSpacing(10)
  for i,(key,name) in enumerate(EVENTS.items()):g.addWidget(button(name,lambda checked=False,key=key:self.host.start(key),i==0),i//2,i%2)
  c.addLayout(g);c.addWidget(button('Stop current performance',self.host.stop));v.addWidget(f);v.addStretch()
 def tasks_page(self):
  v=self.page('Tasks','Create, prioritize and track your work. Daily planning is saved locally.');self.task_page=TaskPage(self.host);v.addWidget(self.task_page,1)
 def character(self):
  v=self.page('Spider-Man','Generated 3D model · 37 joints · 13 signature entrances');f,c=card('Performance controls','Use shuffle for variety, or select an individual skill.');self.entrance=combo(SKILLS,self.host.settings.entrance);self.speed=combo(SPEEDS,self.host.settings.speed);self.language=combo(LANGUAGES,self.host.settings.language);self.humour=combo(HUMOURS,self.host.settings.humour)
  for label,key,widget in [('Entrance','entrance',self.entrance),('Playback speed','speed',self.speed),('Dialogue language','language',self.language),('Humour','humour',self.humour)]:
   r=QHBoxLayout();r.addWidget(plain(label));r.addStretch();r.addWidget(widget,1);c.addLayout(r);widget.currentIndexChanged.connect(lambda _,key=key,widget=widget:self.host.change(key,widget.currentData()))
  c.addWidget(button('Preview selected skill',lambda:self.host.start('water'),True));v.addWidget(f);v.addStretch()
 def settings_page(self):
  v=self.page('Settings','Preferences are saved locally on your computer.');f,c=card('Appearance and interruptions');self.theme=combo({'dark':'Dark','light':'Light'},self.host.settings.theme);self.theme.currentIndexChanged.connect(lambda _:self.host.change('theme',self.theme.currentData()));c.addWidget(plain('Theme'));c.addWidget(self.theme)
  self.monitor=combo(self.host.monitors(),self.host.settings.monitor);self.monitor.currentIndexChanged.connect(lambda _:self.host.change('monitor',self.monitor.currentData()));c.addWidget(plain('Display for next performance'));c.addWidget(self.monitor)
  self.dnd=QCheckBox('Do not disturb (stop and block performances)');self.dnd.setChecked(self.host.settings.dnd);self.dnd.toggled.connect(lambda val:self.host.change('dnd',val));c.addWidget(self.dnd)
  self.fullscreen=QCheckBox('Suppress performances over full-screen apps');self.fullscreen.setChecked(self.host.settings.fullscreen);self.fullscreen.toggled.connect(lambda val:self.host.change('fullscreen',val));c.addWidget(self.fullscreen)
  self.autostart=QCheckBox('Start DexMate silently when I sign in to Windows');self.autostart.setEnabled(sys.platform=='win32');self.autostart.setChecked(startup_enabled());self.autostart.toggled.connect(self.host.toggle_startup);c.addWidget(self.autostart)
  self.quick_hotkey=QCheckBox('Enable global quick task shortcut');self.quick_hotkey.setChecked(self.host.settings.quick_hotkey);self.quick_hotkey.setEnabled(sys.platform=='win32');self.quick_hotkey.toggled.connect(lambda val:self.host.change('quick_hotkey',val));c.addWidget(self.quick_hotkey)
  mod,key=hotkey_parts(self.host.settings.hotkey_chord);self.hotkey_mod=combo({k:k for k in HOTKEY_MODIFIERS},mod);self.hotkey_key=combo({k:k for k in HOTKEY_KEYS},key);r=QHBoxLayout();r.addWidget(self.hotkey_mod);r.addWidget(self.hotkey_key);c.addLayout(r)
  for w in (self.hotkey_mod,self.hotkey_key):w.setEnabled(sys.platform=='win32');w.currentIndexChanged.connect(lambda _:self.host.change('hotkey_chord',self.hotkey_mod.currentData()+'+'+self.hotkey_key.currentData()))
  self.hotkey_status=plain('Checking shortcut…','muted');c.addWidget(self.hotkey_status);c.addWidget(plain('Choose another shortcut if registration fails. Quick add task is always available from the tray menu.','muted'))
  self.timeout=TimeoutControl(self.host.settings.response_timeout);self.timeout.valueChanged.connect(lambda val:self.host.change('response_timeout',val));c.addWidget(self.timeout);v.addWidget(f)
  f,c=card('Automatic reminders','First use of day · logout after 7 PM / shutdown · active-use breaks')
  self.reminder_checks={}
  for key,title in [('morning_enabled','Morning task planning'),('evening_enabled','Evening review on logout / shutdown'),('water_enabled','Water reminders'),('movement_enabled','Walking / movement breaks')]:
   w=QCheckBox(title);w.setChecked(getattr(self.host.settings,key));w.toggled.connect(lambda val,key=key:self.host.change(key,val));c.addWidget(w);self.reminder_checks[key]=w
  for key,title,maxval in [('water_minutes','Water interval',180),('movement_minutes','Movement interval',240),('snooze_minutes','Snooze interval',30)]:
   w=QSpinBox();w.setRange(1,maxval);w.setSuffix(' min');w.setValue(getattr(self.host.settings,key));w.valueChanged.connect(lambda val,key=key:self.host.change(key,val));c.addWidget(plain(title));c.addWidget(w)
  c.addWidget(plain('Movement uses Windows input-idle duration only, not posture. Five minutes away resets the movement timer. Shutdown cannot guarantee an interactive prompt; pending reviews reopen next session.','muted'));v.addWidget(f);v.addStretch()
 def diagnostics(self):
  v=self.page('Diagnostics','Local diagnostics for the desktop integration.');f,c=card('Runtime status');c.addWidget(self.status2);c.addWidget(plain('Data folder: '+str(self.host.data),'muted'));c.addWidget(plain('Log: dexmate.log · no screen capture or keystroke logging','muted'));c.addWidget(button('Stop current performance',self.host.stop));v.addWidget(f);f,c=card('Verification scope','Windows transparency, click-through, multi-monitor DPI, tray behaviour and GPU performance require local acceptance testing. Task storage is local SQLite. Automatic reminder scheduling is enabled; session notifications and idle detection need Windows acceptance.');v.addWidget(f);v.addStretch()
 def closeEvent(self,event):
  if self.host.tray_available and not self.host.quitting:event.ignore();self.hide()
  else:event.accept();self.host.quit()

class Host:
 def __init__(self,app,data,cpu=False):
  self.app=app;self.data=data;self.cpu=cpu;self.tasks=TaskStore(data/'tasks.sqlite3');self.reviews=ReviewStore(self.tasks);self.scheduler=Scheduler();self.scheduled=None;self.after_performance=None;self.followup_scheduled=False;self.shown_recorded=False;self.review_dialog=None;self.task_dialog=None;self.plan_dialog=None;self.settings=Settings.load(data/'settings.json');self.icon=icon();self.app.setWindowIcon(self.icon);self.quitting=False;self.busy=False;self.ready=False;self.generation=0;self.overlay=None;self.profile=None;self.policy=None;self.screen=None;self.area=None;self.popup_key=None;self.poll_pending=False;self.started=0;self.talk_since=None;self.last_full_check=0;self.backend='Not loaded';self.payload=None;self.fallback=False;self.responding=False;self.phase="loading";self.phase_since=0;self.last_snapshot=0;self.seen_active=False;self.tray_available=QSystemTrayIcon.isSystemTrayAvailable()
  self.reclaim_timer=QTimer();self.reclaim_timer.setSingleShot(True);self.reclaim_timer.setInterval(90000);self.reclaim_timer.timeout.connect(self.reclaim_overlay);self.timer=QTimer();self.timer.setInterval(200);self.timer.timeout.connect(self.poll);self.popup=ReminderPopup(self);self.dashboard=Dashboard(self);self.dashboard.task_page.refresh();self.tray=None;self.tray_hover=None;self.dnd_action=None;self.quick_action=None;self.last_idle=None;self.last_blocked=False
  if self.tray_available:
   self.tray=QSystemTrayIcon(self.icon,app);self.tray.setToolTip('DexMate · running in background');self.menu=QMenu();self.tray_summary=TraySummary();summary_action=QWidgetAction(self.menu);summary_action.setDefaultWidget(self.tray_summary);self.menu.addAction(summary_action);self.menu.addSeparator();self.menu.aboutToShow.connect(lambda:self.refresh_reminders());self.menu.addAction('Open dashboard',self.show_dashboard);self.quick_action=self.menu.addAction('Quick add task',self.quick_task);self.menu.addAction('Today’s priorities',self.choose_plan);self.menu.addAction('Review before shutdown',self.manual_review);self.menu.addSeparator();self.menu.addAction('Test water reminder',lambda:self.start('water'));self.menu.addAction('Test movement break',lambda:self.start('movement'));self.menu.addAction('Surprise me',lambda:self.start('entertainment'));self.menu.addAction('Stop performance',self.stop);self.menu.addSeparator();self.dnd_action=QAction('Do not disturb',self.menu);self.dnd_action.setCheckable(True);self.dnd_action.setChecked(self.settings.dnd);self.dnd_action.toggled.connect(lambda x:self.change('dnd',x));self.menu.addAction(self.dnd_action);self.menu.addAction('Exit DexMate',self.quit);self.tray.setContextMenu(self.menu);self.tray.activated.connect(lambda reason:self.show_dashboard() if reason==QSystemTrayIcon.ActivationReason.DoubleClick else None);self.tray.show();self.tray_hover=TrayHover(self.tray,self.menu,app)
  self.hotkey=QuickHotkey(app,self.quick_task,self.settings.quick_hotkey,self.settings.hotkey_chord);self.apply_theme();self.status('Running in background' if self.tray_available else 'System tray unavailable — dashboard mode');
  if sys.platform=='win32' and self.settings.quick_hotkey and not self.hotkey.registered:self.status('Quick task shortcut unavailable — use tray menu')
  app.screenRemoved.connect(lambda *_:self.stop() if self.busy else None)
  self.session_events=SessionEvents(app,self.dashboard,self.session_changed);self.schedule_timer=QTimer();self.schedule_timer.setInterval(5000);self.schedule_timer.timeout.connect(self.schedule_tick);self.schedule_timer.start()
  self.last_schedule_day=datetime.now().date().isoformat();self.refresh_hotkey();self.refresh_reminders()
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
  if key=='theme':self.apply_theme()
  if key in ('quick_hotkey','hotkey_chord'):
   self.hotkey.configure(self.settings.hotkey_chord,self.settings.quick_hotkey);self.refresh_hotkey()
  if key in self.dashboard.reminder_checks:
   widget=self.dashboard.reminder_checks[key]
   if widget.isChecked()!=value:widget.blockSignals(True);widget.setChecked(value);widget.blockSignals(False)
   if not value and self.scheduled and self.scheduled.event==key.removesuffix('_enabled'):self.stop()
  if key=='dnd':
   for widget in (self.dashboard.dnd,self.dnd_action):
    if widget is not None and widget.isChecked()!=value:widget.blockSignals(True);widget.setChecked(value);widget.blockSignals(False)
   if value:self.stop();self.status('Do not disturb enabled')
   else:self.status('Ready')
  self.refresh_reminders()
 def refresh_hotkey(self):
  chord=self.settings.hotkey_chord
  label=chord+' — registered' if self.hotkey.registered else chord+' — disabled' if not self.settings.quick_hotkey else chord+' — unavailable; use tray menu or change shortcut'
  self.dashboard.hotkey_status.setText(label);name='Quick add task ('+chord+')' if self.hotkey.registered else 'Quick add task';self.dashboard.quick_button.setText(name)
  if self.quick_action:self.quick_action.setText(name)
 def reset_timer(self,event):
  if self.scheduled and self.scheduled.event==event:self.stop()
  self.scheduler.reset_timer(event);self.refresh_reminders()
 def refresh_reminders(self,db=None,local=None):
  if self.quitting:return
  local=local or datetime.now()
  try:
   db=db if db is not None else self.reviews.overview(local.date().isoformat())
   rows=overview(self.scheduler,self.settings,local,self.last_idle,db,self.last_blocked or self.settings.dnd,time.monotonic())
   for event,row in rows.items():
    self.dashboard.reminder_rows[event].update_row(row)
   if self.tray:
    self.tray_summary.update_rows(rows,self.settings.theme)
    if self.tray_hover:self.tray_hover.update_rows(rows,self.settings.theme,tray_text(rows))
    else:self.tray.setToolTip(tray_text(rows))
  except ERRORS:log.exception('Reminder overview unavailable')
 def record_reminder_shown(self):
  if self.scheduled and not self.shown_recorded:
   self.shown_recorded=True
   try:self.reviews.record_shown(self.scheduled.event)
   except ERRORS:log.exception('Could not save last reminder timestamp')
   self.refresh_reminders()
 def toggle_startup(self,value):
  try:set_startup(value);self.status('Windows startup enabled' if value else 'Windows startup disabled')
  except OSError as e:
   log.error('Startup setting failed: %s',e);self.dashboard.autostart.blockSignals(True);self.dashboard.autostart.setChecked(startup_enabled());self.dashboard.autostart.blockSignals(False);self.status('Could not update Windows startup')
 def show_dashboard(self):self.dashboard.showNormal();self.dashboard.raise_();self.dashboard.activateWindow();self.dashboard.task_page.refresh();self.refresh_reminders()
 def quick_task(self,checked=False,task=None):
  if self.task_dialog is not None:self.task_dialog.raise_();self.task_dialog.activateWindow();return
  d=TaskDialog(self.tasks,task,self.dashboard if self.dashboard.isVisible() else None);self.task_dialog=d;d.setStyleSheet(style(self.settings.theme));d.finished.connect(lambda *_:self.task_closed());d.show();d.raise_();d.activateWindow()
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
  self.plan_dialog=None;self.dashboard.task_page.refresh();self.refresh_reminders()
  if d:d.deleteLater()
 def manual_review(self,checked=False):
  self.open_review(datetime.now().date().isoformat())
 def open_review(self,for_day,scheduled=False):
  if self.review_dialog is not None:self.review_dialog.raise_();self.review_dialog.activateWindow();return
  try:
   self.reviews.request(for_day,'manual');d=ReviewDialog(self.reviews,for_day,self.dashboard if self.dashboard.isVisible() else None)
  except ERRORS as e:failure(self.dashboard if self.dashboard.isVisible() else None,e);return
  self.review_dialog=d;d.setStyleSheet(style(self.settings.theme));d.finished.connect(lambda result:self.review_closed(result,scheduled));d.show();d.raise_();d.activateWindow()
 def review_closed(self,result,scheduled=False):
  d=self.review_dialog
  if d and not self.quitting and result==0:self.skip_daily(Reminder('evening',d.for_day))
  self.review_dialog=None;self.dashboard.task_page.refresh();self.refresh_reminders()
  if d:d.deleteLater()
 def session_changed(self,kind):
  local=datetime.now()
  if kind=='lock':
   self.scheduler.session(True);self.stop();self.refresh_reminders();return
  if kind=='unlock':
   self.scheduler.session(False);self.refresh_reminders();return
  if self.settings.evening_enabled and self.scheduler.should_review(local,kind):
   try:self.reviews.request(local.date().isoformat(),kind)
   except ERRORS:log.exception('Could not persist pending session review')
 def schedule_tick(self):
  if self.quitting:return
  local=datetime.now();date=local.date().isoformat()
  try:
   if date!=self.last_schedule_day:self.last_schedule_day=date;self.dashboard.task_page.refresh()
   blocked_now=bool(self.busy or self.task_dialog or self.plan_dialog or self.review_dialog or self.after_performance or blocked(self.settings,False,fullscreen_active()))
   idle=idle_seconds();self.last_idle=idle;self.last_blocked=blocked_now
   # One lightweight transaction reads actual plan, review and last-shown metadata.
   db=self.reviews.overview(date)
   item=self.scheduler.tick(time.monotonic(),local,idle,self.settings,db['plan_saved'],db['pending_review'],blocked_now,morning_skipped=db['morning_skipped'])
   if item and self.start(item.event,scheduled=item):self.scheduler.started(item)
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
   self.profile=QWebEngineProfile('DexMateLocal',self.app);self.profile.setPersistentStoragePath(str(self.data/'web-storage'));self.profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.NoCache);self.profile.downloadRequested.connect(lambda request:request.cancel());self.policy=LocalOnly(ROOT/'assets/desktop_overlay.html',self.profile);self.profile.setUrlRequestInterceptor(self.policy)
  self.overlay=Overlay(self.profile,self.policy,self.cpu);self.overlay.loaded.connect(self.loaded);self.overlay.failed.connect(self.renderer_failed);self.ready=False
 def start(self,event,scheduled=None):
  reason=blocked(self.settings,self.busy,fullscreen_active())
  if reason:self.status(reason);return False
  if not verify_runtime(ROOT):self.status('Renderer integrity check failed — re-extract the release');return False
  self.screen=self.choose_screen()
  if self.screen is None:self.status('No screen available');return False
  self.area=self.screen.availableGeometry();self.generation+=1;gen=self.generation;self.busy=True;self.seen_active=False;self.started=time.monotonic();self.last_snapshot=self.started;self.phase_since=self.started;self.phase="loading";self.fallback=False;self.responding=False;self.talk_since=None;self.popup_key=None;self.payload=self.settings.request(event);self.scheduled=scheduled;self.shown_recorded=False;self.status('Starting '+EVENTS[event]);self.ensure_overlay();self.overlay.setGeometry(self.area);self.overlay.show();self.overlay.raise_();self.timer.start()
  if self.ready:QTimer.singleShot(120,lambda:self.begin(gen))
  else:self.overlay.load()
  return True
 def loaded(self,ok):
  if not self.busy:return
  if not ok:self.renderer_failed('Local renderer could not load.');return
  gen=self.generation;self.overlay.js('typeof window.dexDesktop === "object"',lambda ok:self.bridge_ready(gen,ok))
 def bridge_ready(self,gen,ok):
  if not self.busy or gen!=self.generation:return
  if not ok:self.renderer_failed('Renderer initialization failed; see dexmate.log. Try --cpu.');return
  self.ready=True;self.last_snapshot=time.monotonic();QTimer.singleShot(120,lambda:self.begin(gen))
 def begin(self,gen):
  if not self.busy or gen!=self.generation:return
  self.overlay.js('window.dexDesktop.start('+json.dumps(self.payload)+')',lambda ok:self.begin_result(gen,ok))
 def begin_result(self,gen,ok):
  if self.busy and gen==self.generation and not ok:self.renderer_failed('Renderer rejected the performance.')
  elif self.busy and gen==self.generation:self.started=time.monotonic();self.last_snapshot=self.started;self.status('Performing '+EVENTS[self.payload['event']])
 def poll(self):
  if not self.busy:return
  now=time.monotonic()
  if self.fallback:
   if response_expired(now,self.talk_since,self.settings.response_timeout):self.respond('dismiss')
   return
  reason=recovery_reason(now,self.started,self.last_snapshot,self.phase,self.phase_since,self.settings.speed)
  if reason:
   if self.responding or self.phase in ('reaction','exit'):self.renderer_failed(reason)
   else:self.native_fallback(reason)
   return
  if self.screen is None or self.screen not in self.app.screens() or self.screen.availableGeometry()!=self.area:self.stop();self.status('Display changed — preview stopped');return
  if self.settings.fullscreen and now-self.last_full_check>1:
   self.last_full_check=now
   if fullscreen_active():self.stop();self.status('Full-screen app detected — preview stopped');return
  if not self.ready or self.poll_pending:return
  self.poll_pending=True;gen=self.generation;self.overlay.js('JSON.stringify(window.dexDesktop.snapshot())',lambda s:self.snapshot(gen,s))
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
   if response_expired(time.monotonic(),self.talk_since,self.settings.response_timeout):self.respond('dismiss');return
  else:self.talk_since=None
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
  self.popup.update_content({'mode':'talk','event':self.payload['event'],'title':EVENTS[self.payload['event']],'line':fallback_line(ROOT/'assets/desktop_overlay.html',self.payload),'root':{'x':.5,'y':.65}},self.area);self.talk_since=time.monotonic();self.record_reminder_shown()
 def respond(self,action):
  if self.busy and (self.ready or self.fallback) and not self.responding and action in ('done','snooze','dismiss'):
   self.responding=True;self.phase='responding';self.phase_since=time.monotonic()
   if self.scheduled and self.scheduler.inflight:
    item=self.scheduler.response(action,time.monotonic(),self.settings.snooze_minutes)
    if item and item.event in ('morning','evening'):
     if action=='dismiss':self.skip_daily(item)
     elif action=='done':self.after_performance=item;self.followup_scheduled=True
   elif action=='done' and self.payload and self.payload['event'] in ('morning','evening'):self.after_performance=Reminder(self.payload['event'],datetime.now().date().isoformat());self.followup_scheduled=False
   if self.fallback:self.finish();return
   gen=self.generation;self.overlay.js('window.dexDesktop.respond('+json.dumps(action)+')',lambda ok:self.response_result(gen,ok));self.popup.hide();self.popup_key=None
 def response_result(self,gen,ok):
  if self.busy and gen==self.generation and not ok:self.renderer_failed('Renderer could not complete response')
 def finish(self,allow_followup=True):
  self.timer.stop();self.busy=False;self.fallback=False;self.responding=False;self.seen_active=False;self.poll_pending=False;self.generation+=1;self.popup.hide();self.popup_key=None
  if self.overlay:self.overlay.hide();self.reclaim_timer.start()
  self.scheduler.interrupted(time.monotonic());self.scheduled=None
  item=self.after_performance;self.after_performance=None
  if item and allow_followup and not self.quitting and not self.scheduler.locked and not self.settings.dnd:
   if item.event=='morning':self.choose_plan(for_day=item.date,scheduled=self.followup_scheduled)
   else:self.open_review(item.date,scheduled=self.followup_scheduled)
  self.status('Ready · idle rendering stopped');self.refresh_reminders()
 def stop(self):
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
  self.app.quit()
