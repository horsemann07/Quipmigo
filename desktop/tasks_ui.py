"""Native Qt task dashboard and compact task-entry / daily-plan dialogs."""
import sqlite3
from PySide6.QtCore import Qt,QDate
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QWidget,QDialog,QVBoxLayout,QHBoxLayout,QFormLayout,QLineEdit,QComboBox,QCheckBox,QDateEdit,QLabel,QPushButton,QTableWidget,QTableWidgetItem,QHeaderView,QAbstractItemView,QMessageBox,QDialogButtonBox,QListWidget,QListWidgetItem)
from tasks.store import PRIORITIES,STATUSES,day
from .polish import CalendarButton

ERRORS=(ValueError,sqlite3.Error,OSError)

def combo(options,selected=None):
    w=QComboBox()
    for k,v in options.items():w.addItem(v,k)
    w.setCurrentIndex(max(0,w.findData(selected)));return w

def button(text,callback,primary=False):
    b=QPushButton(text);b.clicked.connect(callback)
    if primary:b.setObjectName('primary')
    return b

def label(text,role=None):
    w=QLabel(text);w.setTextFormat(Qt.TextFormat.PlainText);w.setWordWrap(True)
    if role:w.setObjectName(role)
    return w

def failure(parent,e): QMessageBox.warning(parent,'DexMate tasks',str(e))

class TaskDialog(QDialog):
    def __init__(self,store,task=None,parent=None):
        super().__init__(parent);self.store=store;self.task=task;self.created_id=None;self.setWindowTitle('Edit task' if task else 'Quick add task');self.setMinimumWidth(380)
        v=QVBoxLayout(self);v.setContentsMargins(15,13,15,13);v.setSpacing(9);v.addWidget(label('✦  Edit task' if task else '＋  Quick add task','sectionTitle'))
        self.description=QLineEdit(task['description'] if task else '');self.description.setMaxLength(500);self.description.setPlaceholderText('What needs to be done?');v.addWidget(self.description)
        row=QHBoxLayout();self.has_due=QCheckBox('Due date');self.has_due.setChecked(bool(task and task['due_date']));row.addWidget(self.has_due);self.due=CalendarButton();self.due.setDate(QDate.fromString(task['due_date'],'yyyy-MM-dd') if task and task['due_date'] else QDate.currentDate());self.due.dateSelected.connect(lambda:self.has_due.setChecked(True));row.addWidget(self.due,1);v.addLayout(row)
        self.priority=combo(PRIORITIES,task['priority'] if task else 'medium');self.status=combo(STATUSES,task['status'] if task else 'todo');row=QHBoxLayout()
        for title,w in [('Priority',self.priority),('Status',self.status)]:
            col=QVBoxLayout();col.addWidget(label(title,'smallMuted'));col.addWidget(w);row.addLayout(col,1)
        v.addLayout(row);buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);buttons.accepted.connect(self.save);buttons.rejected.connect(self.reject);buttons.button(QDialogButtonBox.StandardButton.Save).setObjectName('primary');v.addWidget(buttons);self.description.setFocus();self.resize(400,230)
    def save(self):
        values=(self.description.text(),self.due.date().toString('yyyy-MM-dd') if self.has_due.isChecked() else None,self.priority.currentData(),self.status.currentData())
        try:
            if self.task:self.store.update(self.task['id'],*values)
            else:self.created_id=self.store.add(*values)
        except ERRORS as e:failure(self,e);return
        self.accept()

class PlanDialog(QDialog):
    def __init__(self,store,parent=None,for_day=None):
        super().__init__(parent);self.store=store;self.for_day=day(for_day);self.setWindowTitle('Daily priorities');self.resize(650,500)
        self.existing=store.plan(self.for_day);self.saved_ids={t['id'] for t in self.existing['tasks']} if self.existing else set()
        active=store.list(status='pending');self.tasks=active+[t for t in self.existing['tasks'] if t['id'] not in {a['id'] for a in active}] if self.existing else active
        # Pending choices are already in priority/due-date order; completed selections remain visible.
        v=QVBoxLayout(self);v.addWidget(label('Choose today’s priorities','title'));v.addWidget(label(self.for_day+' · High → Medium → Low; earliest due date first.','muted'))
        row=QHBoxLayout();self.limit=combo({3:'Top 3',5:'Top 5'},self.existing['task_limit'] if self.existing else 3);row.addWidget(self.limit);row.addWidget(button('Suggest priorities',self.suggest));row.addWidget(button('＋ Add task',self.add_task,True));self.count=label('');row.addWidget(self.count,1);v.addLayout(row)
        self.search=QLineEdit();self.search.setPlaceholderText('Search tasks…');v.addWidget(self.search);self.items=QListWidget();v.addWidget(self.items,1);self.search.textChanged.connect(self.filter)
        self.populate(self.saved_ids)
        self.items.itemChanged.connect(self.changed);self.limit.currentIndexChanged.connect(self.changed_limit)
        self.hint=label('You can choose fewer tasks or save an empty plan for a free day.','muted');v.addWidget(self.hint)
        b=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);b.accepted.connect(self.save);b.rejected.connect(self.reject);b.button(QDialogButtonBox.StandardButton.Save).setObjectName('primary');v.addWidget(b)
        if not self.existing:self.suggest()
        else:self.refresh_count()
    def populate(self,selected):
        active=self.store.list(status='pending');self.tasks=active+[t for t in self.existing['tasks'] if t['id'] not in {a['id'] for a in active}] if self.existing else active
        self.items.blockSignals(True);self.items.clear()
        for t in self.tasks:
            value=f"{PRIORITIES[t['priority']]}  ·  {t['due_date'] or 'No due date'}  ·  {t['description']}"
            if t['archived']:value+='  [Archived]'
            elif t['status']=='done':value+='  [Completed]'
            item=QListWidgetItem(value);item.setData(Qt.ItemDataRole.UserRole,t['id']);item.setFlags(item.flags()|Qt.ItemFlag.ItemIsUserCheckable);item.setCheckState(Qt.CheckState.Checked if t['id'] in selected else Qt.CheckState.Unchecked);self.items.addItem(item)
        self.items.blockSignals(False);self.filter(self.search.text());self.refresh_count()
    def add_task(self):
        selected=self.selected();d=TaskDialog(self.store,parent=self);d.setStyleSheet(self.styleSheet())
        if d.exec()==QDialog.DialogCode.Accepted:
            if d.created_id is not None and len(selected)<self.limit.currentData():selected.append(d.created_id)
            self.search.clear();self.populate(selected)
    def selected(self):return [self.items.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.items.count()) if self.items.item(i).checkState()==Qt.CheckState.Checked]
    def refresh_count(self):self.count.setText(f'{len(self.selected())}/{self.limit.currentData()} selected' if self.items.count() else 'No tasks yet — add one')
    def changed(self,item):
        if len(self.selected())>self.limit.currentData():
            self.items.blockSignals(True);item.setCheckState(Qt.CheckState.Unchecked);self.items.blockSignals(False)
        self.refresh_count()
    def set_selected(self,ids):
        ids=set(ids);self.items.blockSignals(True)
        for i in range(self.items.count()):
            item=self.items.item(i);item.setCheckState(Qt.CheckState.Checked if item.data(Qt.ItemDataRole.UserRole) in ids else Qt.CheckState.Unchecked)
        self.items.blockSignals(False);self.refresh_count()
    def changed_limit(self,*_):self.set_selected(self.selected()[:self.limit.currentData()])
    def suggest(self):
        try:self.set_selected([t['id'] for t in self.store.suggest(self.limit.currentData())])
        except ERRORS as e:failure(self,e)
    def filter(self,text):
        for i in range(self.items.count()):
            item=self.items.item(i);item.setHidden(text.casefold() not in item.text().casefold())
    def save(self):
        try:self.store.save_plan(self.selected(),self.limit.currentData(),self.for_day)
        except ERRORS as e:failure(self,e);return
        self.accept()

class TaskPage(QWidget):
    def __init__(self,host):
        super().__init__();self.host=host;self.store=host.tasks
        v=QVBoxLayout(self);v.setContentsMargins(0,0,0,0);v.setSpacing(12)
        self.summary=label('','sectionTitle');v.addWidget(self.summary)
        row=QHBoxLayout();row.addWidget(button('+ New task',host.quick_task,True));row.addWidget(button('Choose today’s top 3 / 5',host.choose_plan));row.addStretch();v.addLayout(row)
        self.plan_summary=label('','muted');v.addWidget(self.plan_summary)
        filters=QHBoxLayout();self.search=QLineEdit();self.search.setPlaceholderText('Search tasks…');filters.addWidget(self.search,2);self.priority=combo({'all':'All priorities',**PRIORITIES},'all');filters.addWidget(self.priority);self.status=combo({'all':'All statuses','pending':'Pending',**STATUSES},'all');filters.addWidget(self.status);v.addLayout(filters)
        self.archived=QCheckBox('Show archived tasks');self.today_only=QCheckBox('Today’s selected tasks only');r=QHBoxLayout();r.addWidget(self.archived);r.addWidget(self.today_only);r.addStretch();v.addLayout(r)
        self.table=QTableWidget(0,5);self.table.setHorizontalHeaderLabels(['Task description','Due date','Priority','Status','Today']);self.table.horizontalHeader().setSectionResizeMode(0,QHeaderView.ResizeMode.Stretch)
        for i in range(1,5):self.table.horizontalHeader().setSectionResizeMode(i,QHeaderView.ResizeMode.ResizeToContents)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows);self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection);self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers);self.table.verticalHeader().setVisible(False);self.table.setAlternatingRowColors(False);self.table.setMinimumHeight(230);self.table.setWordWrap(False);v.addWidget(self.table,1)
        row=QHBoxLayout();self.edit=button('Edit',self.edit_task);self.complete=button('Mark completed',self.toggle_complete);self.archive=button('Archive',self.archive_task)
        for w in (self.edit,self.complete,self.archive):row.addWidget(w)
        row.addStretch();v.addLayout(row);v.addWidget(label('Sorted by priority and due date. Archived tasks can be restored.','muted'))
        for w,s in ((self.search,self.search.textChanged),(self.priority,self.priority.currentIndexChanged),(self.status,self.status.currentIndexChanged),(self.archived,self.archived.toggled),(self.today_only,self.today_only.toggled)):s.connect(self.refresh)
        self.table.itemSelectionChanged.connect(self.selection_changed);self.table.cellDoubleClicked.connect(lambda *_:self.edit_task());self.refresh()
    def current_id(self):
        item=self.table.item(self.table.currentRow(),0);return item.data(Qt.ItemDataRole.UserRole) if item else None
    def refresh(self,*_):
        current=self.current_id();today=day()
        try:
            stats=self.store.stats(today);plan=self.store.plan(today);rows=self.store.list(self.search.text(),self.status.currentData(),self.priority.currentData(),self.archived.isChecked())
        except ERRORS as e:failure(self,e);return
        self.summary.setText(f"{stats['pending']} pending   ·   {stats['done']} completed   ·   {stats['overdue']} overdue")
        dashboard=getattr(self.host,"dashboard",None)
        if dashboard is not None and hasattr(dashboard,"task_overview"):dashboard.task_overview.setText(self.summary.text())
        ranked={t['id']:t['rank'] for t in plan['tasks']} if plan else {}
        self.plan_summary.setText(f"Today ({today}): {sum(t['status']=='done' for t in plan['tasks'])}/{len(ranked)} priorities completed · Top {plan['task_limit']}" if plan else f'Today ({today}): no daily plan selected yet.')
        if self.today_only.isChecked():rows=[t for t in rows if t['id'] in ranked]
        self.table.setRowCount(0);self.table.setRowCount(len(rows))
        for i,t in enumerate(rows):
            overdue=t['status']!='done' and t['due_date'] and t['due_date']<today
            values=[t['description'],(t['due_date'] or '—')+(' !' if overdue else ''),PRIORITIES[t['priority']],STATUSES[t['status']],str(ranked[t['id']]) if t['id'] in ranked else '—']
            for j,value in enumerate(values):
                item=QTableWidgetItem(value);item.setToolTip(value);item.setData(Qt.ItemDataRole.UserRole,t['id']);self.table.setItem(i,j,item)
                if j==1 and overdue:item.setForeground(QColor('#e05b72'))
                if j==3 and t['status']=='done':item.setForeground(QColor('#2ca77b'))
            if t['id']==current:self.table.selectRow(i)
        self.selection_changed()
    def selection_changed(self):
        exists=self.current_id() is not None and bool(self.table.selectedItems());active=exists and not self.archived.isChecked()
        self.edit.setEnabled(active);self.complete.setEnabled(active);self.archive.setEnabled(exists);self.archive.setText('Restore' if self.archived.isChecked() else 'Archive')
        if active:
            item=self.table.item(self.table.currentRow(),3);self.complete.setText('Reopen task' if item and item.text()==STATUSES['done'] else 'Mark completed')
    def edit_task(self):
        if not self.edit.isEnabled():return
        try:t=self.store.get(self.current_id())
        except ERRORS as e:failure(self,e);return
        self.host.quick_task(task=t)
    def toggle_complete(self):
        if not self.complete.isEnabled():return
        try:
            t=self.store.get(self.current_id());self.store.set_status(t['id'],'todo' if t['status']=='done' else 'done');self.refresh()
        except ERRORS as e:failure(self,e)
    def archive_task(self):
        if not self.archive.isEnabled():return
        restore=self.archived.isChecked()
        if not restore and QMessageBox.question(self,'Archive task','Archive this task? You can restore it later.')!=QMessageBox.StandardButton.Yes:return
        try:self.store.archive(self.current_id(),not restore);self.refresh()
        except ERRORS as e:failure(self,e)

class ReviewDialog(QDialog):
    def __init__(self,reviews,for_day,parent=None):
        super().__init__(parent);self.reviews=reviews;self.for_day=for_day;self.setWindowTitle('Evening task review');self.resize(650,510)
        self.items=reviews.items(for_day);record=reviews.get(for_day);self.saved=bool(record and record['saved_at'])
        v=QVBoxLayout(self);v.addWidget(label('Evening task review','title'));v.addWidget(label(for_day+' · Check newly completed tasks. Unfinished tasks remain available tomorrow.','muted'))
        if self.saved:v.addWidget(label('Review already saved. This is the saved snapshot.','muted'))
        else:v.addWidget(label('Checked tasks are marked completed when saved. Cancel skips this review without changing task status.','muted'))
        v.addWidget(button('＋ Add task',self.add_task,True));self.list=QListWidget();v.addWidget(self.list,1);self.count=label('');v.addWidget(self.count)
        self.populate(set())
        self.list.itemChanged.connect(self.refresh);self.refresh()
        b=QDialogButtonBox(QDialogButtonBox.StandardButton.Close if self.saved else QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel)
        b.rejected.connect(self.reject);b.accepted.connect(self.save)
        if not self.saved:b.button(QDialogButtonBox.StandardButton.Save).setObjectName('primary')
        v.addWidget(b)
    def populate(self,selected):
        self.list.blockSignals(True);self.list.clear()
        for t in self.items:
            value=('Today’s plan · ' if t['planned'] else '')+PRIORITIES[t['priority']]+' · '+t['description']+(' [Archived]' if t['archived'] else '')
            i=QListWidgetItem(value);i.setData(Qt.ItemDataRole.UserRole,t['id']);i.setFlags(i.flags()|Qt.ItemFlag.ItemIsUserCheckable);i.setCheckState(Qt.CheckState.Checked if t['completed'] or t['id'] in selected else Qt.CheckState.Unchecked)
            if t['completed'] or t['archived'] or self.saved:i.setFlags(i.flags() & ~Qt.ItemFlag.ItemIsUserCheckable)
            self.list.addItem(i)
        self.list.blockSignals(False);self.refresh()
    def add_task(self):
        selected=set(self.checked());d=TaskDialog(self.reviews.tasks,parent=self);d.setStyleSheet(self.styleSheet())
        if d.exec()==QDialog.DialogCode.Accepted and d.created_id is not None:
            if not self.saved and self.for_day==day():
                try:self.reviews.add_current_task(self.for_day,d.created_id);self.items=self.reviews.items(self.for_day);self.populate(selected)
                except ERRORS as e:failure(self,e)
            else:QMessageBox.information(self,'Task saved','Added to your current task list. The historical review remains unchanged.')
    def checked(self):return [self.list.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.list.count()) if self.list.item(i).checkState()==Qt.CheckState.Checked]
    def refresh(self,*_):self.count.setText(f'{len(self.checked())} completed / {len(self.items)} listed' if self.items else 'No tasks to review — add one')
    def save(self):
        try:self.reviews.save(self.for_day,self.items,self.checked())
        except ERRORS as e:failure(self,e);return
        self.accept()
