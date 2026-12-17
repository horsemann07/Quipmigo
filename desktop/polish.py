"""Native UI components; no changes to the character renderer."""
from PySide6.QtCore import Qt,QDate,Signal
from PySide6.QtGui import QColor,QPainter,QPen,QPixmap
from PySide6.QtWidgets import (QWidget,QFrame,QLabel,QVBoxLayout,QHBoxLayout,QPushButton,QSlider,QProgressBar,QDialog,QCalendarWidget,QDialogButtonBox)
from .core import ROOT

COLORS={'water':('#38bdf8','#0369a1','💧'),'movement':('#4ade80','#15803d','🚶'),'morning':('#fbbf24','#a16207','☀'),'evening':('#a78bfa','#6d28d9','☾'),'entertainment':('#fb7185','#be123c','✦')}

def text(value='',name=''):
    w=QLabel(value);w.setTextFormat(Qt.TextFormat.PlainText);w.setWordWrap(True);w.setObjectName(name);return w

def accent(event,theme):return COLORS[event][0 if theme=='dark' else 1]

def controls_style(theme):
    dark=theme=='dark';fg='#edf4ff' if dark else '#15233b';bg='#111827' if dark else '#f4f7fc';panel='#202c40' if dark else '#ffffff';border='#394b65' if dark else '#c5d2e4';muted='#a7b8d2' if dark else '#536780';arrow=(ROOT/'assets/ui'/('down-dark.png' if dark else 'down-light.png')).as_posix();up=(ROOT/'assets/ui'/('up-dark.png' if dark else 'up-light.png')).as_posix()
    return f'''QWidget{{font-family:"Segoe UI";font-size:13px;}} QDialog,QWidget#dashboard{{background:{bg};}} QPushButton{{padding:7px 12px;min-height:18px;border-radius:9px;}} QPushButton#primary{{background:#c72d50;color:white;}} QPushButton:focus,QComboBox:focus,QLineEdit:focus,QSpinBox:focus{{border:1px solid #7c9cf5;}} QComboBox,QSpinBox{{padding:7px 30px 7px 10px;}} QComboBox::drop-down{{subcontrol-origin:padding;subcontrol-position:top right;width:27px;border:none;}} QComboBox::down-arrow,QSpinBox::down-arrow{{image:url("{arrow}");width:12px;height:8px;}} QSpinBox::up-arrow{{image:url("{up}");width:12px;height:8px;}} QSpinBox::up-button,QSpinBox::down-button{{subcontrol-origin:border;width:24px;background:transparent;border:none;}} QSpinBox::up-button{{subcontrol-position:top right;}} QSpinBox::down-button{{subcontrol-position:bottom right;}} QCalendarWidget QWidget{{background:{panel};color:{fg};}} QCalendarWidget QToolButton{{color:{fg};background:{panel};border:1px solid {border};border-radius:6px;padding:5px;}} QCalendarWidget QAbstractItemView{{background:{panel};color:{fg};selection-background-color:#526bd1;selection-color:white;}} QCalendarWidget QSpinBox{{color:{fg};background:{panel};}} QLabel#smallMuted{{color:{muted};font-size:11px;}} QLabel#bigClock{{font-size:26px;font-weight:700;}} QLabel#popupTitle{{font-size:13px;font-weight:700;}} QLabel#popupJoke{{font-size:17px;font-weight:600;}} QFrame#polishCard{{background:{panel};border:1px solid {border};border-radius:13px;}} QSlider::groove:horizontal{{height:8px;background:{border};border-radius:4px;}} QSlider::sub-page:horizontal{{background:#627eea;border-radius:4px;}} QSlider::handle:horizontal{{background:#f8fafc;border:2px solid #627eea;width:17px;margin:-5px 0;border-radius:9px;}} QProgressBar{{border:0;background:{border};border-radius:3px;height:6px;max-height:6px;}} QProgressBar::chunk{{border-radius:3px;}}'''

class CalendarButton(QPushButton):
    """Whole control opens a calendar, not a tiny platform-specific arrow."""
    dateSelected=Signal()
    def __init__(self):
        super().__init__();self._date=QDate.currentDate();self.setDate(self._date);self.clicked.connect(self.open_calendar)
    def date(self):return self._date
    def setDate(self,date):
        if date.isValid():self._date=date;self.setText('▦  '+date.toString('dd MMM yyyy')+'  ▾')
    def open_calendar(self):
        d=QDialog(self);d.setWindowTitle('Choose due date');d.setStyleSheet(self.window().styleSheet());layout=QVBoxLayout(d);cal=QCalendarWidget();cal.setGridVisible(True);cal.setSelectedDate(self._date);layout.addWidget(cal)
        b=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel);b.accepted.connect(d.accept);b.rejected.connect(d.reject);layout.addWidget(b);cal.clicked.connect(lambda _:d.accept());cal.activated.connect(lambda _:d.accept())
        if d.exec()==QDialog.DialogCode.Accepted:self.setDate(cal.selectedDate());self.dateSelected.emit()

class TimeoutControl(QWidget):
    valueChanged=Signal(int)
    def __init__(self,value):
        super().__init__();v=QVBoxLayout(self);v.setContentsMargins(0,3,0,3);r=QHBoxLayout();r.addWidget(text('Auto-dismiss duration','sectionTitle'));self.readout=text('','bigClock');r.addWidget(self.readout,0,Qt.AlignmentFlag.AlignRight);v.addLayout(r);self.slider=QSlider(Qt.Orientation.Horizontal);self.slider.setRange(0,30);self.slider.setSingleStep(1);v.addWidget(self.slider);r=QHBoxLayout()
        for n in (0,5,10,15,20,25,30):r.addWidget(text(str(n)+'s','smallMuted'),1,Qt.AlignmentFlag.AlignHCenter)
        v.addLayout(r);r=QHBoxLayout();self.presets={}
        for n in (0,5,10,30):
            b=QPushButton('Off' if n==0 else f'{n} sec');b.setCheckable(True);b.clicked.connect(lambda _,n=n:self.setValue(n));self.presets[n]=b;r.addWidget(b)
        v.addLayout(r);self.hint=text('','muted');v.addWidget(self.hint);self.slider.valueChanged.connect(self.changed);self.setValue(value);self.changed(value)
    def value(self):return self.slider.value()
    def setValue(self,n):self.slider.setValue(n);self.changed(self.slider.value(),False)
    def changed(self,n,emit=True):
        self.readout.setText('Off' if n==0 else f'{n} sec');self.readout.setStyleSheet('color:#22a96d;');self.hint.setText('Wait for manual response.' if n==0 else f'Exit begins {n} seconds after dialogue appears.');
        for k,b in self.presets.items():b.setChecked(k==n);b.setObjectName('primary' if k==n else '');b.style().unpolish(b);b.style().polish(b)
        if emit:self.valueChanged.emit(n)

class ReminderCard(QFrame):
    def __init__(self,event,title,host):
        super().__init__();self.setObjectName('polishCard');self.reminder_event=event;self.host=host;v=QVBoxLayout(self);v.setContentsMargins(14,11,14,11);v.setSpacing(6);r=QHBoxLayout();self.symbol=text(COLORS[event][2]);self.symbol.setStyleSheet('font-size:22px;');r.addWidget(self.symbol);left=QVBoxLayout();left.setSpacing(2);left.addWidget(text(title,'sectionTitle'));self.status=text('Waiting…','muted');left.addWidget(self.status);r.addLayout(left,1);self.clock=text('','bigClock');r.addWidget(self.clock,0,Qt.AlignmentFlag.AlignRight);v.addLayout(r)
        self.bar=QProgressBar();self.bar.setRange(0,1000);self.bar.setTextVisible(False);self.bar.setVisible(event in ('water','movement'));v.addWidget(self.bar);self.last=text('','smallMuted');v.addWidget(self.last);r=QHBoxLayout();self.toggle=QPushButton('Pause');self.toggle.clicked.connect(lambda:host.change(event+'_enabled',not getattr(host.settings,event+'_enabled')));r.addWidget(self.toggle)
        if event in ('water','movement'):
            b=QPushButton('↻  Reset timer');b.clicked.connect(lambda:host.reset_timer(event));r.addWidget(b)
        v.addLayout(r)
    def update_row(self,row):
        e=self.reminder_event;settings=self.host.settings;c=accent(e,settings.theme);self.symbol.setStyleSheet(f'font-size:22px;color:{c};');self.clock.setStyleSheet(f'color:{c};');self.status.setText(row['status']);self.last.setText('Last reminder: '+row['last']);self.toggle.setText('Ⅱ  Pause' if getattr(settings,e+'_enabled') else '▶  Resume')
        if e in ('water','movement'):
            self.clock.setText(row['next']);remaining=self.host.scheduler.remaining(e,settings);total=(settings.snooze_minutes if e in self.host.scheduler.snoozes else getattr(settings,e+'_minutes'))*60;self.bar.setValue(round(1000*max(0,min(1,1-remaining/max(1,total)))));self.bar.setStyleSheet(f'QProgressBar::chunk{{background:{c};border-radius:3px;}}')
        else:self.clock.setText('✓' if 'saved' in row['status'] else '–' if 'skipped' in row['status'].lower() else '◷')

class TraySummary(QFrame):
    def __init__(self):
        super().__init__();self.setObjectName('polishCard');self.setMinimumWidth(260);v=QVBoxLayout(self);v.setContentsMargins(13,10,13,10);header=QHBoxLayout();mark=QLabel();mark.setPixmap(QPixmap(str(ROOT/'assets/branding/symbol.png')).scaled(24,24,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation));header.addWidget(mark);header.addWidget(text('DexMate  ·  Reminders','sectionTitle'),1);v.addLayout(header);self.labels={}
        for e,name in [('water','Water'),('movement','Walking'),('morning','Morning'),('evening','Evening')]:
            r=QHBoxLayout();l=text(COLORS[e][2]+'  '+name);val=text('…');r.addWidget(l,1);r.addWidget(val);v.addLayout(r);self.labels[e]=(l,val)
    def update_rows(self,rows,theme):
        for e,(l,val) in self.labels.items():
            row=rows[e];s=row['status'];c=accent(e,theme);l.setStyleSheet(f'color:{c};font-weight:600;');val.setStyleSheet(f'color:{c};font-weight:700;');val.setText('Paused' if s.startswith('Paused') else 'Showing' if s=='Reminder showing' else 'Done' if 'saved' in s else 'Skipped' if 'skipped' in s.lower() else row['next'] if e in ('water','movement') else 'Pending' if 'pending' in s.lower() else 'Waiting')
