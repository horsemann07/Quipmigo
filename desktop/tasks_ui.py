"""Native Qt task dashboard and compact task-entry / daily-plan dialogs."""
import sqlite3
from PySide6.QtCore import Qt,QDate,QRectF
from PySide6.QtGui import QColor,QPalette,QPainter,QFontMetrics,QTextDocument
from PySide6.QtWidgets import (QWidget,QDialog,QVBoxLayout,QHBoxLayout,QFormLayout,QLineEdit,QComboBox,QCheckBox,QDateEdit,QLabel,QPushButton,QTableWidget,QTableWidgetItem,QHeaderView,QAbstractItemView,QMessageBox,QDialogButtonBox,QListWidget,QListWidgetItem,QTabBar,QInputDialog,QFrame,QMenu,QSizePolicy,QStyledItemDelegate,QStyle,QStyleOptionViewItem,QPlainTextEdit,QTextBrowser,QTabWidget)
from tasks.store import PRIORITIES,STATUSES,day,PROJECT_UNASSIGNED,DEADLINE_DAYS,MAX_TASK_NOTES
from tasks.deadlines import deadline_label,deadline_counts
from tasks.hydration import HydrationStore, water_label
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

def failure(parent,e): QMessageBox.warning(parent,'Quipmigo tasks',str(e))

class MarkdownPreview(QTextBrowser):
    # Notes are local text only: do not load remote or local linked resources.
    def loadResource(self,kind,name):return None

class TaskDialog(QDialog):
    def __init__(self,store,task=None,parent=None,project_id=None):
        super().__init__(parent);self.store=store;self.task=task;self.created_id=None;self.setWindowTitle('Edit task' if task else 'Quick add task');self.setMinimumWidth(380)
        v=QVBoxLayout(self);v.setContentsMargins(15,13,15,13);v.setSpacing(9);v.addWidget(label('✦  Edit task' if task else '＋  Quick add task','sectionTitle'))
        self.description=QLineEdit(task['description'] if task else '');self.description.setMaxLength(500);self.description.setPlaceholderText('What needs to be done?');v.addWidget(self.description)
        project_row=QHBoxLayout();project_row.addWidget(label('Project','smallMuted'));self.project=combo({},None);self.load_projects(task.get('project_id') if task else project_id);project_row.addWidget(self.project,1);project_row.addWidget(button('+ Project',self.add_project));v.addLayout(project_row)
        row=QHBoxLayout();self.has_due=QCheckBox('Due date');self.has_due.setChecked(bool(task and task['due_date']));row.addWidget(self.has_due);self.due=CalendarButton();self.due.setDate(QDate.fromString(task['due_date'],'yyyy-MM-dd') if task and task['due_date'] else QDate.currentDate());self.due.dateSelected.connect(lambda:self.has_due.setChecked(True));row.addWidget(self.due,1);v.addLayout(row)
        self.priority=combo(PRIORITIES,task['priority'] if task else 'medium');self.status=combo(STATUSES,task['status'] if task else 'todo');row=QHBoxLayout()
        for title,w in [('Priority',self.priority),('Status',self.status)]:
            col=QVBoxLayout();col.addWidget(label(title,'smallMuted'));col.addWidget(w);row.addLayout(col,1)
        v.addLayout(row)
        existing=task.get('notes','') if task else ''
        self.has_notes=QCheckBox('Add notes (optional)');self.has_notes.setChecked(bool(existing));v.addWidget(self.has_notes)
        self.notes_panel=QWidget();nl=QVBoxLayout(self.notes_panel);nl.setContentsMargins(0,0,0,0);nl.setSpacing(5)
        self.notes_tabs=QTabWidget();self.notes_tabs.setDocumentMode(True)
        self.notes=QPlainTextEdit();self.notes.setPlaceholderText('Add details, bullet points or a short checklist…');self.notes.setPlainText(existing);self.notes.setMinimumHeight(135)
        self.notes_preview=MarkdownPreview();self.notes_preview.setOpenLinks(False);self.notes_preview.setOpenExternalLinks(False);self.notes_preview.setMinimumHeight(135)
        self.notes_tabs.addTab(self.notes,'Write');self.notes_tabs.addTab(self.notes_preview,'Preview');nl.addWidget(self.notes_tabs)
        self.notes_count=label('','smallMuted');nl.addWidget(self.notes_count);v.addWidget(self.notes_panel)
        self.notes.textChanged.connect(self.update_notes);self.notes_tabs.currentChanged.connect(self.update_notes);self.has_notes.toggled.connect(self.toggle_notes)
        self.notes_panel.setVisible(self.has_notes.isChecked());self.update_notes()
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);buttons.accepted.connect(self.save);buttons.rejected.connect(self.reject);buttons.button(QDialogButtonBox.StandardButton.Save).setObjectName('primary');v.addWidget(buttons);self.description.setFocus();self.resize(430,490 if existing else 300)
    def toggle_notes(self,enabled):
        self.notes_panel.setVisible(enabled)
        if enabled:self.resize(max(self.width(),430),max(self.height(),490));self.notes.setFocus()
        else:self.adjustSize()
    def update_notes(self,*_):
        source=self.notes.toPlainText();count=len(source)
        self.notes_count.setText(f'{count}/{MAX_TASK_NOTES} characters · Markdown supported')
        if self.notes_tabs.currentIndex()==1:
            self.notes_preview.document().setMarkdown(source[:MAX_TASK_NOTES],QTextDocument.MarkdownFeature.MarkdownDialectGitHub|QTextDocument.MarkdownFeature.MarkdownNoHTML)
    def load_projects(self,selected):
        self.project.clear();self.project.addItem(PROJECT_UNASSIGNED,None)
        for p in self.store.projects():self.project.addItem(p['name'],p['id'])
        self.project.setCurrentIndex(max(0,self.project.findData(selected)))
    def add_project(self):
        name,ok=QInputDialog.getText(self,'New project','Project name:')
        if not ok:return
        try:self.load_projects(self.store.add_project(name))
        except ERRORS as e:failure(self,e)
    def save(self):
        values=(self.description.text(),self.due.date().toString('yyyy-MM-dd') if self.has_due.isChecked() else None,self.priority.currentData(),self.status.currentData(),self.project.currentData())
        try:
            notes=self.notes.toPlainText() if self.has_notes.isChecked() else ''
            if self.task:self.store.update(self.task['id'],*values,notes=notes)
            else:self.created_id=self.store.add(*values,notes=notes)
        except ERRORS as e:failure(self,e);return
        self.accept()

class PlanDialog(QDialog):
    SNOOZE=2
    def __init__(self,store,parent=None,for_day=None):
        super().__init__(parent);self.store=store;self.for_day=day(for_day);self.setWindowTitle('Daily priorities');self.resize(700,650)
        self.existing=store.plan(self.for_day);self.saved_ids={t['id'] for t in self.existing['tasks']} if self.existing else set()
        active=store.list(status='pending');self.tasks=active+[t for t in self.existing['tasks'] if t['id'] not in {a['id'] for a in active}] if self.existing else active
        # Pending choices are already in priority/due-date order; completed selections remain visible.
        v=QVBoxLayout(self);v.addWidget(label('Choose today’s priorities','title'));v.addWidget(label(self.for_day+' · High → Medium → Low; earliest due date first.','muted'))
        self.deadline_panel=QFrame();self.deadline_panel.setObjectName('polishCard');dv=QVBoxLayout(self.deadline_panel)
        self.deadline_header=label('Upcoming deadlines','sectionTitle');dv.addWidget(self.deadline_header)
        self.deadline_items=QListWidget();self.deadline_items.setMaximumHeight(116);self.deadline_items.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection);dv.addWidget(self.deadline_items);v.addWidget(self.deadline_panel)

        row=QHBoxLayout();self.limit=combo({3:'Top 3',5:'Top 5'},self.existing['task_limit'] if self.existing else 3);row.addWidget(self.limit);row.addWidget(button('Suggest priorities',self.suggest));row.addWidget(button('＋ Add task',self.add_task,True));self.edit_button=button('Edit selected',self.edit_task);self.edit_button.setEnabled(False);row.addWidget(self.edit_button);self.count=label('');row.addWidget(self.count,1);v.addLayout(row)
        self.search=QLineEdit();self.search.setPlaceholderText('Search tasks…');v.addWidget(self.search);self.items=QListWidget();v.addWidget(self.items,1);self.search.textChanged.connect(self.filter)
        self.populate(self.saved_ids)
        self.items.itemDoubleClicked.connect(self.edit_double_clicked);self.items.currentItemChanged.connect(self.edit_selection);self.items.itemChanged.connect(self.changed);self.limit.currentIndexChanged.connect(self.changed_limit)
        self.hint=label('You can choose fewer tasks or save an empty plan for a free day.','muted');v.addWidget(self.hint)
        b=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);b.accepted.connect(self.save);b.rejected.connect(self.reject);b.button(QDialogButtonBox.StandardButton.Save).setObjectName('primary');b.addButton('Snooze',QDialogButtonBox.ButtonRole.ActionRole).clicked.connect(lambda:self.done(self.SNOOZE));v.addWidget(b)
        if not self.existing:self.suggest()
        else:self.refresh_count()
    def refresh_deadlines(self):
        tasks=self.store.due_soon(self.for_day);self.deadline_panel.setVisible(bool(tasks));self.deadline_items.clear()
        self.deadline_header.setText('Deadlines  ·  '+deadline_counts(tasks,self.for_day))
        for t in tasks:
            item=QListWidgetItem(f"{deadline_label(t,self.for_day)}  ·  {t['project_name']}  ·  {t['description']}")
            item.setToolTip(item.text())
            item.setForeground(QColor('#e05b72' if t['due_date']<self.for_day else '#d99a38'))
            self.deadline_items.addItem(item)
    def populate(self,selected):
        self.refresh_deadlines()
        active=self.store.list(status='pending');ids={a['id'] for a in active};extra=[]
        for task_id in self.saved_ids | set(selected):
            if task_id not in ids:
                try:extra.append(self.store.get(task_id))
                except ERRORS:pass
        self.tasks=active+extra
        self.items.blockSignals(True);self.items.clear()
        for t in self.tasks:
            value=f"{PRIORITIES[t['priority']]}  ·  {t['due_date'] or 'No due date'}  ·  {t.get('project_name',PROJECT_UNASSIGNED)}  ·  {t['description']}"
            flag=deadline_label(t,self.for_day)
            if flag:value+='  ['+flag+']'
            if t['archived']:value+='  [Archived]'
            elif t['status']=='done':value+='  [Completed]'
            item=QListWidgetItem(value);item.setData(Qt.ItemDataRole.UserRole,t['id']);item.setFlags(item.flags()|Qt.ItemFlag.ItemIsUserCheckable);item.setCheckState(Qt.CheckState.Checked if t['id'] in selected else Qt.CheckState.Unchecked);self.items.addItem(item)
        self.items.blockSignals(False);self.filter(self.search.text());self.refresh_count();self.edit_selection()
    def add_task(self):
        selected=self.selected();d=TaskDialog(self.store,parent=self);d.setStyleSheet(self.styleSheet())
        if d.exec()==QDialog.DialogCode.Accepted:
            if d.created_id is not None and len(selected)<self.limit.currentData():selected.append(d.created_id)
            self.search.clear();self.populate(selected)
    def edit_selection(self,*_):
        item=self.items.currentItem()
        task=next((t for t in self.tasks if item and t['id']==item.data(Qt.ItemDataRole.UserRole)),None)
        self.edit_button.setEnabled(bool(task and not task['archived']))
    def edit_double_clicked(self,item):
        self.items.setCurrentItem(item);self.edit_selection();self.edit_task()
    def edit_task(self):
        item=self.items.currentItem()
        if not item or not self.edit_button.isEnabled():return
        task_id=item.data(Qt.ItemDataRole.UserRole);selected=self.selected()
        try:task=self.store.get(task_id)
        except ERRORS as e:failure(self,e);return
        if task['archived']:return
        d=TaskDialog(self.store,task=task,parent=self);d.setStyleSheet(self.styleSheet())
        if d.exec()==QDialog.DialogCode.Accepted:
            self.populate(selected)
            self.edit_selection()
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

class TaskColumnDelegate(QStyledItemDelegate):
    """Compact, aligned due date metadata and status/priority badges."""
    def __init__(self,page,column):
        super().__init__(page.table);self.page=page;self.column=column
    def paint(self,painter,option,index):
        opt=QStyleOptionViewItem(option);self.initStyleOption(opt,index)
        value=opt.text;opt.text=''
        widget=opt.widget or self.page.table
        widget.style().drawControl(QStyle.ControlElement.CE_ItemViewItem,opt,painter,widget)
        dark=getattr(getattr(self.page.host,'settings',None),'theme','dark')=='dark'
        selected=bool(opt.state & QStyle.StateFlag.State_Selected)
        painter.save();painter.setClipRect(opt.rect);painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect=QRectF(opt.rect).adjusted(8,3,-8,-3)
        font=opt.font
        if self.column==2:
            due,sep,flag=value.partition(' · ')
            painter.setFont(font);painter.setPen(QColor('#ffffff' if selected else '#e8eef7' if dark else '#38342e'))
            if flag:
                upper=QRectF(rect.x(),rect.y(),rect.width(),rect.height()/2)
                lower=QRectF(rect.x(),rect.y()+rect.height()/2,rect.width(),rect.height()/2)
                painter.drawText(upper,Qt.AlignmentFlag.AlignVCenter|Qt.AlignmentFlag.AlignLeft,due)
                font.setPixelSize(11);painter.setFont(font)
                color='#ffe0e4' if selected else ('#fda4af' if dark else '#a5273b') if 'overdue' in flag else ('#f2c375' if dark else '#805710')
                painter.setPen(QColor(color));painter.drawText(lower,Qt.AlignmentFlag.AlignVCenter|Qt.AlignmentFlag.AlignLeft,flag)
            else:painter.drawText(rect,Qt.AlignmentFlag.AlignVCenter|Qt.AlignmentFlag.AlignLeft,due)
        else:
            colors={
                'High':('#552b3a','#fecdd3','#f3d9d8','#9f2538'),
                'Medium':('#4e3c20','#f5d397','#efdfb9','#76500a'),
                'Low':('#234137','#a6e3c1','#d8e5d2','#2c6348'),
                'To do':('#303d50','#c6d3e7','#e4ded0','#544c3e'),
                'In progress':('#253b63','#bdd4ff','#dae2e9','#315170'),
                'Completed':('#234137','#a6e3c1','#d8e5d2','#285d42')}
            bg,fg,light_bg,light_fg=colors.get(value,colors['To do'])
            if not dark:bg,fg=light_bg,light_fg
            # Preserve semantic colors even on a highlighted row.
            font.setPixelSize(11);font.setWeight(font.Weight.DemiBold);painter.setFont(font)
            width=min(rect.width(),QFontMetrics(font).horizontalAdvance(value)+16)
            pill=QRectF(rect.center().x()-width/2,rect.center().y()-11,width,22)
            painter.setPen(Qt.PenStyle.NoPen);painter.setBrush(QColor(bg));painter.drawRoundedRect(pill,6,6)
            painter.setPen(QColor(fg));painter.drawText(pill,Qt.AlignmentFlag.AlignCenter,value)
        painter.restore()


class TaskPage(QWidget):
    def __init__(self,host):
        super().__init__();self.host=host;self.store=host.tasks;self.setObjectName('taskPage')
        v=QVBoxLayout(self);v.setContentsMargins(0,0,0,0);v.setSpacing(10)
        # Title, overall counts and primary actions occupy a single header.
        row=QHBoxLayout();row.setSpacing(8)
        head=QVBoxLayout();head.setSpacing(2);head.addWidget(label('Tasks','title'))
        self.summary=label('','smallMuted');head.addWidget(self.summary);row.addLayout(head,1)
        self.plan_button=button('Plan today',host.choose_plan);self.new_button=button('+ New task',self.new_task,True)
        row.addWidget(self.plan_button);row.addWidget(self.new_button);v.addLayout(row)

        # Project management appears on the same line as its view switch.
        row=QHBoxLayout();row.setSpacing(8);self.tabs=QTabBar();self.tabs.addTab('Open tasks');self.tabs.addTab('By project');self.tabs.addTab('Completed');self.tabs.setExpanding(False);self.tabs.setDrawBase(False);row.addWidget(self.tabs)
        self.project_panel=QWidget();pr=QHBoxLayout(self.project_panel);pr.setContentsMargins(0,0,0,0);pr.setSpacing(6)
        self.project=QComboBox();self.project.setAccessibleName('Project');self.project.setMinimumWidth(110);self.project.setMaximumWidth(240);pr.addWidget(self.project,1)
        add_project_button=button('+ Project',self.add_project);add_project_button.setFixedWidth(100);pr.addWidget(add_project_button)
        self.manage_projects=QPushButton('Manage');self.manage_projects.setFixedWidth(96);self.manage_projects.setToolTip('Rename or remove selected project');m=QMenu(self.manage_projects);self.rename=m.addAction('Rename project',self.rename_project);self.remove=m.addAction('Remove project',self.remove_project);self.manage_projects.setMenu(m);pr.addWidget(self.manage_projects);pr.addStretch()
        row.addWidget(self.project_panel,1);row.addStretch()
        self.plan_summary=label('','smallMuted');self.plan_summary.setWordWrap(False);self.plan_summary.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter);row.addWidget(self.plan_summary);v.addLayout(row)

        # Frequently used filters remain visible. Sort, due and scope use an
        # optional second row rather than occupying space all the time.
        filters=QHBoxLayout();filters.setSpacing(7)
        self.search=QLineEdit();self.search.setPlaceholderText('Search tasks or projects…');self.search.setClearButtonEnabled(True);self.search.setMinimumWidth(100);filters.addWidget(self.search,1)
        self.status=combo({'all':'All open','pending':'Pending','todo':STATUSES['todo'],'in_progress':STATUSES['in_progress']},'all');self.status.setFixedWidth(142);filters.addWidget(self.status)
        self.priority=combo({'all':'All priorities',**PRIORITIES},'all');self.priority.setFixedWidth(142);filters.addWidget(self.priority)
        self.filter_button=QPushButton('Filters ▾');self.filter_button.setCheckable(True);self.filter_button.setMinimumWidth(96);filters.addWidget(self.filter_button)
        self.clear_filters=button('Clear',self.reset_filters);filters.addWidget(self.clear_filters);v.addLayout(filters)
        self.filter_panel=QFrame();self.filter_panel.setObjectName('taskFilterPanel');r=QHBoxLayout(self.filter_panel);r.setContentsMargins(8,6,8,6);r.setSpacing(8)
        self.sort=combo({'priority':'Priority → due date','due_date':'Earliest due date','newest':'Newest first','description':'Task A–Z','status':'Status'},'priority');self.sort.setMinimumWidth(130);self.sort.setMaximumWidth(185)
        self.due_filter=combo({'all':'Any due date','attention':'Overdue + upcoming','overdue':'Overdue','today':'Due today','upcoming':f'Next {DEADLINE_DAYS} days','none':'No due date'},'all');self.due_filter.setMinimumWidth(125);self.due_filter.setMaximumWidth(175)
        r.addWidget(self.sort,1);r.addWidget(self.due_filter,1)
        self.archived=QCheckBox('Archived');self.today_only=QCheckBox('Today’s priorities');r.addWidget(self.archived);r.addWidget(self.today_only);r.addStretch()
        self.sort.setAccessibleName('Sort tasks');self.due_filter.setAccessibleName('Due date filter')
        v.addWidget(self.filter_panel);self.filter_panel.hide();self.filter_button.toggled.connect(self.filter_panel.setVisible)

        # Stable column widths prevent one long status or date from pushing
        # the whole task list sideways. Only the task text column expands.
        self.table=QTableWidget(0,6);self.table.setObjectName('taskTable');self.table.setHorizontalHeaderLabels(['Task','Project','Due date','Priority','Status','Today'])
        header=self.table.horizontalHeader();header.setSectionResizeMode(0,QHeaderView.ResizeMode.Stretch);header.setMinimumSectionSize(48)
        for i,width in ((1,118),(2,124),(3,85),(4,104),(5,58)):
            header.setSectionResizeMode(i,QHeaderView.ResizeMode.Fixed);self.table.setColumnWidth(i,width)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows);self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        palette=self.table.palette()
        for group in (QPalette.ColorGroup.Active,QPalette.ColorGroup.Inactive):
            palette.setColor(group,QPalette.ColorRole.Highlight,QColor('#4356a8'));palette.setColor(group,QPalette.ColorRole.HighlightedText,QColor('#ffffff'))
        self.table.setPalette(palette);self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers);self.table.verticalHeader().setVisible(False);self.table.setAlternatingRowColors(True);self.table.setShowGrid(False);self.table.setMinimumHeight(160);self.table.verticalHeader().setDefaultSectionSize(44);header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)
        for column in (3,4,5):self.table.horizontalHeaderItem(column).setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        for column in (2,3,4):self.table.setItemDelegateForColumn(column,TaskColumnDelegate(self,column))
        self.table.setWordWrap(False);v.addWidget(self.table,1)

        # Selection readout and actions share one footer, never two rows.
        row=QHBoxLayout();row.setSpacing(7);self.result=label('','smallMuted');self.result.setWordWrap(False);self.result.setSizePolicy(QSizePolicy.Policy.Ignored,QSizePolicy.Policy.Preferred);row.addWidget(self.result,1)
        self.edit=button('Edit / move',self.edit_task);self.complete=button('Complete',self.toggle_complete);self.archive=button('Archive',self.archive_task)
        for w in (self.edit,self.complete,self.archive):row.addWidget(w)
        v.addLayout(row)
        for signal in (self.search.textChanged,self.priority.currentIndexChanged,self.status.currentIndexChanged,self.sort.currentIndexChanged,self.due_filter.currentIndexChanged,self.archived.toggled,self.today_only.toggled,self.project.currentIndexChanged,self.tabs.currentChanged):signal.connect(self.refresh)
        self.table.itemSelectionChanged.connect(self.selection_changed);self.table.cellDoubleClicked.connect(lambda *_:self.edit_task());self.refresh()
    def update_filter_indicator(self):
        advanced=sum([self.sort.currentIndex()!=0,(self.tabs.currentIndex()!=2 and self.due_filter.currentIndex()!=0),self.archived.isChecked(),self.today_only.isChecked()])
        self.filter_button.setText(f'Filters ({advanced})' if advanced else 'Filters ▾')
        self.clear_filters.setVisible(bool(advanced or self.search.text() or self.priority.currentIndex() or (self.tabs.currentIndex()!=2 and self.status.currentIndex())))
    def current_id(self):
        rows=self.table.selectionModel().selectedRows()
        item=self.table.item(rows[0].row(),0) if rows else None
        return item.data(Qt.ItemDataRole.UserRole) if item else None
    def refresh_projects(self,preferred=None):
        current=self.project.currentData() if preferred is None else preferred
        self.project.blockSignals(True);self.project.clear();self.project.addItem(PROJECT_UNASSIGNED,None)
        for p in self.store.projects():self.project.addItem(p['name'],p['id'])
        self.project.setCurrentIndex(max(0,self.project.findData(current)));self.project.blockSignals(False)
        self.rename.setEnabled(self.project.currentData() is not None);self.remove.setEnabled(self.project.currentData() is not None);self.manage_projects.setEnabled(self.project.currentData() is not None)
    def new_task(self):
        if self.tabs.currentIndex()==2:self.tabs.setCurrentIndex(0)
        self.host.quick_task(project_id=self.project.currentData() if self.tabs.currentIndex()==1 else None)
    def add_project(self):
        name,ok=QInputDialog.getText(self,'Create project','Project name:')
        if not ok:return
        try:self.refresh_projects(self.store.add_project(name));self.refresh()
        except ERRORS as e:failure(self,e)
    def rename_project(self):
        selected=self.project.currentData()
        if selected is None:return
        try:
            current=next(p['name'] for p in self.store.projects() if p['id']==selected)
            name,ok=QInputDialog.getText(self,'Rename project','Project name:',text=current)
            if ok:self.store.rename_project(selected,name);self.refresh()
        except (ValueError,sqlite3.Error,OSError,StopIteration) as e:failure(self,e)
    def remove_project(self):
        selected=self.project.currentData()
        if selected is None:return
        if QMessageBox.question(self,'Remove project','Remove this project? All its tasks are kept under Unassigned, including archived tasks.')!=QMessageBox.StandardButton.Yes:return
        try:self.store.remove_project(selected);self.refresh()
        except ERRORS as e:failure(self,e)
    def reset_filters(self):
        controls=(self.search,self.priority,self.status,self.sort,self.due_filter,self.archived,self.today_only)
        for w in controls:w.blockSignals(True)
        self.search.clear()
        for w in (self.priority,self.status,self.sort,self.due_filter):w.setCurrentIndex(0)
        self.archived.setChecked(False);self.today_only.setChecked(False)
        for w in controls:w.blockSignals(False)
        self.refresh()
    def focus_deadlines(self):
        self.tabs.setCurrentIndex(0);self.reset_filters()
        self.status.setCurrentIndex(self.status.findData('pending'));self.due_filter.setCurrentIndex(self.due_filter.findData('attention'));self.sort.setCurrentIndex(self.sort.findData('due_date'));self.filter_button.setChecked(True)
    def refresh(self,*_):
        current=self.current_id();today=day();by_project=self.tabs.currentIndex()==1;completed=self.tabs.currentIndex()==2
        try:
            self.refresh_projects();self.project_panel.setVisible(by_project);self.plan_summary.setVisible(not by_project);self.table.setColumnHidden(1,by_project);self.status.setEnabled(not completed);self.due_filter.setEnabled(not completed);self.update_filter_indicator()
            stats=self.store.stats(today);plan=self.store.plan(today)
            status='done' if completed else ('pending' if self.status.currentData()=='all' else self.status.currentData())
            rows=self.store.list(self.search.text(),status,self.priority.currentData(),self.archived.isChecked(),project_id=self.project.currentData() if by_project else 'all',sort=self.sort.currentData(),due_filter='all' if completed else self.due_filter.currentData(),for_day=today)
        except ERRORS as e:failure(self,e);return
        self.summary.setText(f"{stats['pending']} open  ·  {stats['done']} completed  ·  {stats['overdue']} overdue")
        dashboard=getattr(self.host,"dashboard",None)
        if dashboard is not None and hasattr(dashboard,'update_task_metrics'):dashboard.update_task_metrics(stats,plan)
        ranked={t['id']:t['rank'] for t in plan['tasks']} if plan else {}
        self.plan_summary.setText(f"Today: {sum(t['status']=='done' for t in plan['tasks'])}/{len(ranked)} priorities done" if plan else 'No plan today')
        if self.today_only.isChecked():rows=[t for t in rows if t['id'] in ranked]
        self.table.blockSignals(True);self.table.setRowCount(0);self.table.setRowCount(len(rows))
        for i,t in enumerate(rows):
            flag=deadline_label(t,today)
            values=[t['description'],t['project_name'],(t['due_date'] or '—')+(' · '+flag if flag else ''),PRIORITIES[t['priority']],STATUSES[t['status']],str(ranked[t['id']]) if t['id'] in ranked else '—']
            for j,value in enumerate(values):
                item=QTableWidgetItem(value);item.setToolTip(value);item.setData(Qt.ItemDataRole.UserRole,t['id']);self.table.setItem(i,j,item)
                if j==0 and t.get('notes'):item.setToolTip(value+'\n\nHas notes — double-click to view or edit')
                if j>=3:item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if j==2 and flag:item.setForeground(QColor('#e05b72' if t['due_date']<today else '#d99a38'))
                if j==3:item.setForeground(QColor({'high':'#fda4af','medium':'#e6b45b','low':'#6fcda3'}[t['priority']]) if '#10141e' in self.window().styleSheet() else QColor({'high':'#be123c','medium':'#986014','low':'#13794e'}[t['priority']]))
                if j==4 and t['status']=='done':item.setForeground(QColor('#2ca77b'))
            if t['id']==current:self.table.selectRow(i)
        self.table.blockSignals(False);self.selection_changed()
    def selection_changed(self):
        exists=self.current_id() is not None and bool(self.table.selectedItems());active=exists and not self.archived.isChecked()
        self.edit.setEnabled(active);self.complete.setEnabled(active);self.archive.setEnabled(exists);self.archive.setText('Restore' if self.archived.isChecked() else 'Archive')
        selected=self.table.selectionModel().selectedRows()
        row=selected[0].row() if selected else -1
        task=self.table.item(row,0) if exists else None
        full=f'{self.table.rowCount()} tasks' + ('  ·  Selected: '+task.text() if task else '  ·  Select a row')
        self.result.setToolTip(full);self.result.setText(full)
        if active:
            item=self.table.item(row,4);self.complete.setText('Reopen task' if item and item.text()==STATUSES['done'] else 'Complete')
        else:self.complete.setText('Reopen task' if self.tabs.currentIndex()==2 else 'Complete')
    def edit_task(self):
        if not self.edit.isEnabled():return
        try:t=self.store.get(self.current_id())
        except ERRORS as e:failure(self,e);return
        self.host.quick_task(task=t)
    def toggle_complete(self):
        if not self.complete.isEnabled():return
        try:
            t=self.store.get(self.current_id());self.store.set_status(t['id'],'todo' if t['status']=='done' else 'done');self.refresh()
            if t['status']!='done' and hasattr(self.host,'task_completed_animation'):self.host.task_completed_animation()
        except ERRORS as e:failure(self,e)
    def archive_task(self):
        if not self.archive.isEnabled():return
        restore=self.archived.isChecked()
        if not restore and QMessageBox.question(self,'Archive task','Archive this task? You can restore it later.')!=QMessageBox.StandardButton.Yes:return
        try:self.store.archive(self.current_id(),not restore);self.refresh()
        except ERRORS as e:failure(self,e)

class ReviewDialog(QDialog):
    SNOOZE=2
    NEXT_EXIT=3
    def __init__(self,reviews,for_day,parent=None,lock_after=False):
        super().__init__(parent);self.reviews=reviews;self.for_day=for_day;self.setWindowTitle('Review before lock' if lock_after else 'Evening task review');self.resize(690,510);self.lock_after=lock_after
        self.items=reviews.items(for_day);record=reviews.get(for_day);self.saved=bool(record and record['saved_at'])
        v=QVBoxLayout(self);v.addWidget(label('Evening task review','title'));v.addWidget(label(for_day+' · Review only the tasks selected in today’s plan. Unfinished tasks stay open.','muted'));water=HydrationStore(reviews.tasks).summary(for_day);self.water_total_label=label('Water logged on this day: '+water_label(water['total_ml']),'sectionTitle');v.addWidget(self.water_total_label)
        if self.saved:v.addWidget(label('Review already saved. This is the saved snapshot.','muted'))
        else:v.addWidget(label('Save marks checked tasks complete. '+('Windows locks only after your choice.' if lock_after else 'Snooze or defer without changing tasks.'),'muted'))
        r=QHBoxLayout();self.add_review_task=button('＋ Add to today’s plan',self.add_task,True);self.add_review_task.setEnabled(not self.saved and self.for_day==day());r.addWidget(self.add_review_task);self.edit_button=button('Edit selected',self.edit_task);self.edit_button.setEnabled(False);r.addWidget(self.edit_button);v.addLayout(r);self.list=QListWidget();v.addWidget(self.list,1);self.count=label('');v.addWidget(self.count)
        self.populate(set())
        self.list.itemDoubleClicked.connect(self.edit_double_clicked);self.list.currentItemChanged.connect(self.edit_selection);self.list.itemChanged.connect(self.refresh);self.refresh()
        if self.saved:
            b=button('Lock now' if lock_after else 'Close',self.accept if lock_after else self.reject,True);v.addWidget(b)
        else:
            r=QHBoxLayout()
            r.addWidget(button('Save && lock' if lock_after else 'Save review',self.save,True))
            r.addWidget(button('Snooze && lock' if lock_after else 'Snooze',lambda:self.done(self.SNOOZE)))
            r.addWidget(button('Defer && lock' if lock_after else 'Next lock/shutdown',lambda:self.done(self.NEXT_EXIT)))
            r.addWidget(button('Cancel lock' if lock_after else 'Skip today',self.reject))
            v.addLayout(r)
    def populate(self,selected):
        self.list.blockSignals(True);self.list.clear()
        for t in self.items:
            value=('Today’s plan · ' if t['planned'] else '')+PRIORITIES[t['priority']]+' · '+t.get('project_name',PROJECT_UNASSIGNED)+' · '+t['description']+(' [Archived]' if t['archived'] else '')
            i=QListWidgetItem(value);i.setData(Qt.ItemDataRole.UserRole,t['id']);i.setFlags(i.flags()|Qt.ItemFlag.ItemIsUserCheckable);i.setCheckState(Qt.CheckState.Checked if t['completed'] or t['id'] in selected else Qt.CheckState.Unchecked)
            if t['completed'] or t['archived'] or self.saved:i.setFlags(i.flags() & ~Qt.ItemFlag.ItemIsUserCheckable)
            self.list.addItem(i)
        self.list.blockSignals(False);self.refresh();self.edit_selection()
    def add_task(self):
        selected=set(self.checked());d=TaskDialog(self.reviews.tasks,parent=self);d.setStyleSheet(self.styleSheet())
        if d.exec()==QDialog.DialogCode.Accepted and d.created_id is not None:
            if not self.saved and self.for_day==day():
                try:self.reviews.add_current_task(self.for_day,d.created_id);self.items=self.reviews.items(self.for_day);self.populate(selected)
                except ERRORS as e:failure(self,e)
            else:QMessageBox.information(self,'Task saved','Added to your current task list. The historical review remains unchanged.')
    def edit_selection(self,*_):
        item=self.list.currentItem()
        task=next((t for t in self.items if item and t['id']==item.data(Qt.ItemDataRole.UserRole)),None)
        self.edit_button.setEnabled(bool(task and not task['archived'] and not self.saved and self.for_day==day()))
    def edit_double_clicked(self,item):
        self.list.setCurrentItem(item);self.edit_selection();self.edit_task()
    def edit_task(self):
        item=self.list.currentItem()
        if not item or not self.edit_button.isEnabled():return
        task_id=item.data(Qt.ItemDataRole.UserRole)
        # Preserve the other checked rows, but let explicit task status edits win.
        selected=set(self.checked())
        try:task=self.reviews.tasks.get(task_id)
        except ERRORS as e:failure(self,e);return
        d=TaskDialog(self.reviews.tasks,task=task,parent=self);d.setStyleSheet(self.styleSheet())
        if d.exec()==QDialog.DialogCode.Accepted:
            try:
                if self.reviews.tasks.get(task_id)['status']!=task['status']:selected.discard(task_id)
                self.reviews.refresh_current_task(self.for_day,task_id);self.items=self.reviews.items(self.for_day);self.populate(selected)
            except ERRORS as e:failure(self,e)
    def checked(self):return [self.list.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.list.count()) if self.list.item(i).checkState()==Qt.CheckState.Checked]
    def refresh(self,*_):self.count.setText(f'{len(self.checked())} completed / {len(self.items)} listed' if self.items else ('No priorities were selected for this day.' if self.saved else 'No priorities selected. Save an empty review or add to today’s plan.'))
    def save(self):
        try:self.reviews.save(self.for_day,self.items,self.checked())
        except ERRORS as e:failure(self,e);return
        self.accept()
