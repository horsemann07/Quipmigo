"""Native UI components; no changes to the character renderer."""
from math import cos,sin,pi
from PySide6.QtCore import Qt,QDate,QTime,QPointF,QRectF,Signal
from PySide6.QtGui import QColor,QPainter,QPen,QPixmap,QTextCharFormat,QFont
from PySide6.QtWidgets import (QWidget,QFrame,QLabel,QVBoxLayout,QHBoxLayout,QPushButton,QSlider,QProgressBar,QDialog,QCalendarWidget,QDialogButtonBox,QTimeEdit)
from .core import ROOT

COLORS={'water':('#38bdf8','#0369a1','💧'),'movement':('#4ade80','#15803d','🚶'),'morning':('#fbbf24','#a16207','☀'),'evening':('#a78bfa','#6d28d9','☾'),'entertainment':('#fb7185','#be123c','✦'),'deadline':('#fda4af','#b91c1c','!')}

def text(value='',name=''):
    w=QLabel(value);w.setTextFormat(Qt.TextFormat.PlainText);w.setWordWrap(True);w.setObjectName(name);return w

def accent(event,theme):return COLORS[event][0 if theme=='dark' else 1]

def set_reminder_graphic(label,event,size=40):
    icon=QPixmap(str(ROOT/'assets/ui'/f'reminder-{event}.png'))
    label.setFixedSize(size,size)
    label.setPixmap(icon.scaled(size,size,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
    label.setAccessibleName({'water':'Glass of water','movement':'Walking person','morning':'Sunrise and checklist','evening':'Crescent moon','deadline':'Deadline calendar','entertainment':'Sparkle'}[event])
    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    label.setStyleSheet('background:transparent;border:0;')

def reminder_graphic(event,size=40):
    w=QLabel();set_reminder_graphic(w,event,size);return w


def controls_style(theme):
    dark=theme=='dark';fg='#edf4ff' if dark else '#39342d';bg='#111827' if dark else '#eae4d7';panel='#202c40' if dark else '#f5efe3';border='#394b65' if dark else '#d0c6b4';muted='#a7b8d2' if dark else '#6b6051';arrow=(ROOT/'assets/ui'/('down-dark.png' if dark else 'down-light.png')).as_posix();up=(ROOT/'assets/ui'/('up-dark.png' if dark else 'up-light.png')).as_posix()
    return f'''QWidget{{font-family:"Segoe UI";font-size:13px;}} QDialog,QWidget#dashboard{{background:{bg};}} QPushButton{{padding:7px 12px;min-height:18px;border-radius:9px;}} QPushButton#primary{{background:#c72d50;color:white;}} QPushButton:focus,QComboBox:focus,QLineEdit:focus,QSpinBox:focus{{border:1px solid #7c9cf5;}} QComboBox,QSpinBox{{padding:7px 30px 7px 10px;}} QComboBox::drop-down{{subcontrol-origin:padding;subcontrol-position:top right;width:27px;border:none;}} QComboBox::down-arrow,QSpinBox::down-arrow,QTimeEdit::down-arrow{{image:url("{arrow}");width:12px;height:8px;}} QSpinBox::up-arrow,QTimeEdit::up-arrow{{image:url("{up}");width:12px;height:8px;}} QSpinBox::up-button,QSpinBox::down-button,QTimeEdit::up-button,QTimeEdit::down-button{{subcontrol-origin:border;width:24px;background:transparent;border:none;}} QSpinBox::up-button,QTimeEdit::up-button{{subcontrol-position:top right;}} QSpinBox::down-button,QTimeEdit::down-button{{subcontrol-position:bottom right;}} QCalendarWidget QWidget{{background:{panel};color:{fg};}} QCalendarWidget QToolButton{{color:{fg};background:{panel};border:1px solid {border};border-radius:6px;padding:5px;}} QCalendarWidget QAbstractItemView{{background:{panel};color:{fg};selection-background-color:#526bd1;selection-color:white;}} QCalendarWidget QSpinBox{{color:{fg};background:{panel};}} QTabBar::tab{{background:{panel};color:{muted};padding:10px 16px;border:1px solid {border};border-radius:8px;margin-right:5px;}} QTabBar::tab:selected{{background:#4356a8;color:white;border:1px solid #6c83eb;font-weight:700;}} QLabel#smallMuted{{color:{muted};font-size:11px;}} QLabel#bigClock{{font-size:26px;font-weight:700;}} QLabel#popupTitle{{font-size:13px;font-weight:700;}} QLabel#popupJoke{{font-size:17px;font-weight:600;}} QFrame#polishCard{{background:{panel};border:1px solid {border};border-radius:13px;}} QSlider::groove:horizontal{{height:8px;background:{border};border-radius:4px;}} QSlider::sub-page:horizontal{{background:#627eea;border-radius:4px;}} QSlider::handle:horizontal{{background:#f8fafc;border:2px solid #627eea;width:17px;margin:-5px 0;border-radius:9px;}} QProgressBar{{border:0;background:{border};border-radius:3px;height:6px;max-height:6px;}} QProgressBar::chunk{{border-radius:3px;}}'''

class DueCalendar(QCalendarWidget):
    """Dim elapsed dates, mark today independently of the selected date."""
    def __init__(self,parent=None,dark=True):
        super().__init__(parent);self.dark=dark;self.today=QDate.currentDate();self.formatted=[]
        self.setGridVisible(True);self.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
        header_fmt=QTextCharFormat()
        header_fmt.setBackground(QColor('#2b3b50' if dark else '#e6dece'))
        header_fmt.setForeground(QColor('#d7e3f3' if dark else '#433a30'))
        header_fmt.setFontWeight(QFont.Weight.DemiBold.value)
        self.setHeaderTextFormat(header_fmt)
        # Qt's default red weekend text has poor contrast in dark mode.
        for weekday in (Qt.DayOfWeek.Monday,Qt.DayOfWeek.Tuesday,Qt.DayOfWeek.Wednesday,Qt.DayOfWeek.Thursday,Qt.DayOfWeek.Friday,Qt.DayOfWeek.Saturday,Qt.DayOfWeek.Sunday):
            fmt=QTextCharFormat();fmt.setForeground(QColor('#edf4ff' if dark else '#39342d'))
            self.setWeekdayTextFormat(weekday,fmt)
        self.currentPageChanged.connect(self.format_page);self.format_page(self.yearShown(),self.monthShown())
    def format_page(self,year,month):
        for d in self.formatted:self.setDateTextFormat(d,QTextCharFormat())
        self.formatted=[]
        first=QDate(year,month,1).addDays(-7)
        muted=QColor('#718096' if self.dark else '#8c8172')
        for i in range(49):
            d=first.addDays(i);fmt=QTextCharFormat()
            if d<self.today:
                fmt.setForeground(muted)
            elif d==self.today:
                fmt.setBackground(QColor('#135b57' if self.dark else '#d1fae5'))
                fmt.setForeground(QColor('#dcfce7' if self.dark else '#065f46'))
                fmt.setFontWeight(QFont.Weight.Bold.value)
            else:continue
            self.setDateTextFormat(d,fmt);self.formatted.append(d)
    def paintCell(self,painter,rect,d):
        super().paintCell(painter,rect,d)
        if d==self.today:
            painter.save();painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(QPen(QColor('#34d399' if self.dark else '#047857'),2))
            painter.setBrush(Qt.BrushStyle.NoBrush);painter.drawRoundedRect(rect.adjusted(2,2,-2,-2),5,5);painter.restore()

class CalendarButton(QPushButton):
    """Whole control opens a calendar; elapsed dates remain selectable."""
    dateSelected=Signal()
    def __init__(self):
        super().__init__();self._date=QDate.currentDate();self.setDate(self._date);self.clicked.connect(self.open_calendar)
    def date(self):return self._date
    def setDate(self,date):
        if date.isValid():self._date=date;self.setText('▦  '+date.toString('dd MMM yyyy')+'  ▾')
    def open_calendar(self):
        d=QDialog(self);d.setWindowTitle('Choose due date');sheet=self.window().styleSheet();d.setStyleSheet(sheet);layout=QVBoxLayout(d)
        today=QDate.currentDate();header=QHBoxLayout();today_label=text('Today · '+today.toString('ddd, dd MMM yyyy'),'sectionTitle');header.addWidget(today_label,1)
        jump=QPushButton('Jump to today');header.addWidget(jump);layout.addLayout(header)
        cal=DueCalendar(d,dark='#111827' in sheet or '#10141e' in sheet);cal.setSelectedDate(self._date);layout.addWidget(cal)
        layout.addWidget(text('Outlined green = today · Faded = past date (still selectable)','smallMuted'))
        jump.clicked.connect(lambda:cal.setSelectedDate(QDate.currentDate()))
        b=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel);b.accepted.connect(d.accept);b.rejected.connect(d.reject);layout.addWidget(b);cal.clicked.connect(lambda _:d.accept());cal.activated.connect(lambda _:d.accept())
        if d.exec()==QDialog.DialogCode.Accepted:self.setDate(cal.selectedDate());self.dateSelected.emit()

class TimeoutControl(QWidget):
    valueChanged=Signal(int)
    def __init__(self,value):
        super().__init__();v=QVBoxLayout(self);v.setContentsMargins(0,3,0,3);r=QHBoxLayout();r.addWidget(text('Auto-dismiss (except evening)','sectionTitle'));self.readout=text('','bigClock');r.addWidget(self.readout,0,Qt.AlignmentFlag.AlignRight);v.addLayout(r);self.slider=QSlider(Qt.Orientation.Horizontal);self.slider.setRange(0,30);self.slider.setSingleStep(1);v.addWidget(self.slider);r=QHBoxLayout()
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

class ClockFace(QWidget):
    def __init__(self,clock,event):
        super().__init__();self.clock=clock;self.kind=event;self.setFixedSize(80,80)
    def setTime(self,value):
        self.clock=value;self.update()
    def paintEvent(self,event):
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        color=QColor('#fbbf24' if self.kind=='morning' else '#a78bfa')
        p.setPen(QPen(color,1.8));p.setBrush(QColor('#263349'));p.drawEllipse(QRectF(2,2,76,76))
        for i in range(12):
            a=i*pi/6;r=29 if i%3==0 else 32
            p.setPen(QPen(QColor('#aab8cd'),2 if i%3==0 else 1));p.drawLine(QPointF(40+sin(a)*r,40-cos(a)*r),QPointF(40+sin(a)*35,40-cos(a)*35))
        for val,r,width in (((self.clock.hour()%12+self.clock.minute()/60)*pi/6,20,4),(self.clock.minute()*pi/30,28,2.5)):
            p.setPen(QPen(color,width,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap));p.drawLine(QPointF(40,40),QPointF(40+sin(val)*r,40-cos(val)*r))
        p.setPen(Qt.PenStyle.NoPen);p.setBrush(color);p.drawEllipse(QRectF(37,37,6,6));p.end()

class ScheduleTime(QWidget):
    changed=Signal(str)
    def __init__(self,value,event):
        super().__init__();t=QTime.fromString(value,'HH:mm');r=QHBoxLayout(self);r.setContentsMargins(0,0,0,0)
        self.face=ClockFace(t,event);r.addWidget(self.face);col=QVBoxLayout();col.setSpacing(4);col.addWidget(text('Not before','smallMuted'))
        self.edit=QTimeEdit(t);self.edit.setDisplayFormat('hh:mm AP');self.edit.setWrapping(True);self.edit.setKeyboardTracking(False);self.edit.setToolTip('Select hours or minutes and use the arrow buttons, scroll wheel or keyboard.');self.edit.timeChanged.connect(self.time_changed);col.addWidget(self.edit);col.addWidget(text('Scroll or type to set time','smallMuted'));r.addLayout(col,1)
    def time_changed(self,t):
        self.face.setTime(t);self.changed.emit(t.toString('HH:mm'))

class ReminderCard(QFrame):
    def __init__(self,event,title,host,compact=False):
        super().__init__();self.setObjectName('polishCard');self.reminder_event=event;self.host=host
        v=QVBoxLayout(self);v.setContentsMargins(11,8,11,8);v.setSpacing(4)
        r=QHBoxLayout();r.setSpacing(7);self.symbol=reminder_graphic(event,34);r.addWidget(self.symbol);left=QVBoxLayout();left.setSpacing(1);self.heading=text(title);self.heading.setStyleSheet('font-weight:650;font-size:14px;');left.addWidget(self.heading);self.status=text('Waiting…','smallMuted');left.addWidget(self.status);r.addLayout(left,1);self.clock=text('','bigClock');self.clock.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter);r.addWidget(self.clock);v.addLayout(r)
        self.bar=QProgressBar();self.bar.setRange(0,1000);self.bar.setTextVisible(False);self.bar.setVisible(event in ('water','movement'));self.bar.setMaximumHeight(5);v.addWidget(self.bar)
        r=QHBoxLayout();r.setSpacing(6);self.last=text('','smallMuted');r.addWidget(self.last,1);self.toggle=QPushButton('Pause');self.toggle.setMaximumWidth(83);self.toggle.setStyleSheet('padding:3px 8px;min-height:18px;font-size:12px;');self.toggle.clicked.connect(lambda:host.change(event+'_enabled',not getattr(host.settings,event+'_enabled')));r.addWidget(self.toggle)
        if event in ('water','movement'):
            b=QPushButton('Reset');b.setMaximumWidth(65);b.setStyleSheet('padding:3px 8px;min-height:18px;font-size:12px;');b.clicked.connect(lambda:host.reset_timer(event));r.addWidget(b)
        v.addLayout(r)
    def update_row(self,row):
        e=self.reminder_event;settings=self.host.settings;c=accent(e,settings.theme)
        background=({'water':'#172d40','movement':'#1a3030','morning':'#302b25','evening':'#2b2841'}[e] if settings.theme=='dark' else {'water':'#e3eced','movement':'#e3eadb','morning':'#f0e5cb','evening':'#e8e1ed'}[e])
        self.setStyleSheet(f'QFrame#polishCard{{background:{background};border:1px solid {c};border-radius:11px;}}')
        self.heading.setStyleSheet(f'color:{c};font-weight:650;font-size:14px;')
        self.clock.setStyleSheet(f'color:{c};font-size:20px;font-weight:750;');self.status.setText(row['status']);self.last.setText('Last: '+row['last']);self.toggle.setText('Pause' if getattr(settings,e+'_enabled') else 'Resume')
        if e in ('water','movement'):
            self.clock.setText(row['next']);remaining=self.host.scheduler.remaining(e,settings);total=(settings.snooze_minutes if e in self.host.scheduler.snoozes else getattr(settings,e+'_minutes'))*60;self.bar.setValue(round(1000*max(0,min(1,1-remaining/max(1,total)))));self.bar.setStyleSheet(f'QProgressBar::chunk{{background:{c};border-radius:3px;}}')
        else:self.clock.setText('✓' if 'saved' in row['status'] else '—' if 'skipped' in row['status'].lower() else row['next'])

class TraySummary(QFrame):
    def __init__(self):
        super().__init__();self.setObjectName('polishCard');self.setMinimumWidth(260);v=QVBoxLayout(self);v.setContentsMargins(13,10,13,10);header=QHBoxLayout();mark=QLabel();mark.setPixmap(QPixmap(str(ROOT/'assets/branding/symbol.png')).scaled(24,24,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation));header.addWidget(mark);header.addWidget(text('Quipmigo  ·  Reminders','sectionTitle'),1);v.addLayout(header);self.labels={}
        for e,name in [('water','Water'),('movement','Walk / stretch'),('morning','Morning'),('evening','Evening')]:
            r=QHBoxLayout();r.addWidget(reminder_graphic(e,23));l=text(name);val=text('…');r.addWidget(l,1);r.addWidget(val);v.addLayout(r);self.labels[e]=(l,val)
    def update_rows(self,rows,theme):
        for e,(l,val) in self.labels.items():
            row=rows[e];s=row['status'];c=accent(e,theme);l.setStyleSheet(f'color:{c};font-weight:600;');val.setStyleSheet(f'color:{c};font-weight:700;');val.setText('Paused' if s.startswith('Paused') else 'Showing' if s=='Reminder showing' else 'Done' if 'saved' in s else 'Skipped' if 'skipped' in s.lower() else row['next'] if e in ('water','movement') else 'Deferred' if 'deferred' in s.lower() else 'Pending' if 'pending' in s.lower() else 'Waiting')
