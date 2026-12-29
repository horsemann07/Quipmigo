"""Local, versioned SQLite task store. No Qt or network dependencies."""
from contextlib import contextmanager
from datetime import date, datetime, timezone, timedelta
from pathlib import Path
import sqlite3

PRIORITIES = {'high': 'High', 'medium': 'Medium', 'low': 'Low'}
STATUSES = {'todo': 'To do', 'in_progress': 'In progress', 'done': 'Completed'}
ORDER = "CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, due_date IS NULL, due_date, id"

PROJECT_UNASSIGNED = 'Unassigned'
DEADLINE_DAYS = 3
_KEEP_PROJECT = object()
_KEEP_NOTES = object()
MAX_TASK_NOTES = 3000
PROJECT_SELECT = "SELECT t.*, COALESCE(p.name, 'Unassigned') AS project_name, COALESCE(n.notes, '') AS notes FROM tasks t LEFT JOIN projects p ON p.id=t.project_id LEFT JOIN task_notes n ON n.task_id=t.id"
SORTS = {
    'priority': "CASE t.priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, t.due_date IS NULL, t.due_date, t.id",
    'due_date': "t.due_date IS NULL, t.due_date, CASE t.priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, t.id",
    'newest': "t.id DESC",
    'description': "t.description COLLATE NOCASE, t.id",
    'status': "CASE t.status WHEN 'in_progress' THEN 0 WHEN 'todo' THEN 1 ELSE 2 END, t.due_date IS NULL, t.due_date, t.id",
}

def day(value=None):
    if value is None: return date.today().isoformat()
    if type(value) is date: return value.isoformat()
    if not isinstance(value, str): raise ValueError('Use YYYY-MM-DD')
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value: raise ValueError('Use YYYY-MM-DD')
    return value

def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')

class TaskStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            version = db.execute('PRAGMA user_version').fetchone()[0]
            if version not in (0, 1, 2, 3): raise RuntimeError('Unsupported task database version; do not overwrite it.')
            if version == 0:
                for statement in (
                    """CREATE TABLE tasks(id INTEGER PRIMARY KEY, description TEXT NOT NULL CHECK(length(description) BETWEEN 1 AND 500), due_date TEXT, priority TEXT NOT NULL CHECK(priority IN ('high','medium','low')), status TEXT NOT NULL CHECK(status IN ('todo','in_progress','done')), archived INTEGER NOT NULL DEFAULT 0 CHECK(archived IN (0,1)), created_at TEXT NOT NULL, updated_at TEXT NOT NULL, completed_at TEXT)""",
                    "CREATE INDEX tasks_active ON tasks(archived,status,priority,due_date)",
                    "CREATE TABLE daily_plans(plan_date TEXT PRIMARY KEY, task_limit INTEGER NOT NULL CHECK(task_limit IN (3,5)), confirmed_at TEXT NOT NULL)",
                    "CREATE TABLE daily_plan_items(plan_date TEXT NOT NULL REFERENCES daily_plans(plan_date) ON DELETE CASCADE, task_id INTEGER NOT NULL REFERENCES tasks(id), rank INTEGER NOT NULL CHECK(rank BETWEEN 1 AND 5), PRIMARY KEY(plan_date,task_id), UNIQUE(plan_date,rank))",
                    'PRAGMA user_version=1',
                ): db.execute(statement)
            if version < 2:
                # Atomic additive migration. Existing task IDs, plans and review rows survive.
                db.execute("CREATE TABLE projects(id INTEGER PRIMARY KEY, name TEXT NOT NULL CHECK(length(name) BETWEEN 1 AND 80), name_key TEXT NOT NULL UNIQUE)")
                db.execute("ALTER TABLE tasks ADD COLUMN project_id INTEGER REFERENCES projects(id) ON DELETE SET NULL")
                db.execute("CREATE INDEX tasks_project ON tasks(project_id,archived,status,due_date)")
                db.execute("CREATE TABLE deadline_notices(task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE, due_date TEXT NOT NULL, notice_date TEXT NOT NULL, PRIMARY KEY(task_id,due_date,notice_date))")
                db.execute('PRAGMA user_version=2')
            if version < 3:
                db.execute("CREATE TABLE water_log(id INTEGER PRIMARY KEY, receipt TEXT NOT NULL UNIQUE, log_date TEXT NOT NULL, amount_ml INTEGER NOT NULL CHECK(typeof(amount_ml)='integer' AND amount_ml BETWEEN 1 AND 2000), logged_at TEXT NOT NULL)")
                db.execute("CREATE INDEX water_log_date ON water_log(log_date,id)")
                db.execute('PRAGMA user_version=3')
            # Independent additive table: older v3 clients can still open this database.
            db.execute("CREATE TABLE IF NOT EXISTS task_notes(task_id INTEGER PRIMARY KEY REFERENCES tasks(id) ON DELETE CASCADE, notes TEXT NOT NULL CHECK(length(notes)<=3000))")
    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        try:
            db.execute('PRAGMA foreign_keys=ON')
            db.execute('PRAGMA trusted_schema=OFF')
            with db: yield db
        finally: db.close()
    @staticmethod
    def validate(description, due_date, priority, status):
        if not isinstance(description,str) or not 1 <= len(description.strip()) <= 500: raise ValueError('Enter a task description (1–500 characters).')
        if priority not in PRIORITIES or status not in STATUSES: raise ValueError('Invalid priority or status.')
        return description.strip(), day(due_date) if due_date else None, priority, status
    @staticmethod
    def project_name(name):
        if not isinstance(name,str) or not 1 <= len(name.strip()) <= 80:
            raise ValueError('Enter a project name (1–80 characters).')
        name=name.strip()
        if name.casefold()==PROJECT_UNASSIGNED.casefold():
            raise ValueError('Unassigned is reserved for tasks without a project.')
        return name
    @staticmethod
    def check_project(db,project_id):
        if project_id is not None and (type(project_id) is not int or not db.execute('SELECT 1 FROM projects WHERE id=?',(project_id,)).fetchone()):
            raise ValueError('Project not found.')
    def add_project(self,name):
        name=self.project_name(name)
        with self.connection() as db:
            try:return db.execute('INSERT INTO projects(name,name_key) VALUES (?,?)',(name,name.casefold())).lastrowid
            except sqlite3.IntegrityError as e:raise ValueError('A project with that name already exists.') from e
    def rename_project(self,project_id,name):
        name=self.project_name(name)
        with self.connection() as db:
            try:
                if db.execute('UPDATE projects SET name=?,name_key=? WHERE id=?',(name,name.casefold(),project_id)).rowcount!=1:
                    raise ValueError('Project not found.')
            except sqlite3.IntegrityError as e:raise ValueError('A project with that name already exists.') from e
    def remove_project(self,project_id):
        # ON DELETE SET NULL preserves all tasks (including archived tasks).
        with self.connection() as db:
            if db.execute('DELETE FROM projects WHERE id=?',(project_id,)).rowcount!=1:raise ValueError('Project not found.')
    def projects(self):
        with self.connection() as db:
            return [dict(r) for r in db.execute("""SELECT p.id,p.name,
                count(CASE WHEN t.archived=0 THEN 1 END) AS total,
                count(CASE WHEN t.archived=0 AND t.status!='done' THEN 1 END) AS pending
                FROM projects p LEFT JOIN tasks t ON t.project_id=p.id
                GROUP BY p.id ORDER BY p.name_key,p.id""")]
    @staticmethod
    def validate_notes(notes):
        if not isinstance(notes,str) or len(notes)>MAX_TASK_NOTES:
            raise ValueError(f'Task notes must be text of at most {MAX_TASK_NOTES} characters.')
        return notes.strip()
    @staticmethod
    def write_notes(db,task_id,notes):
        if notes:
            db.execute('INSERT INTO task_notes(task_id,notes) VALUES (?,?) ON CONFLICT(task_id) DO UPDATE SET notes=excluded.notes',(task_id,notes))
        else:
            db.execute('DELETE FROM task_notes WHERE task_id=?',(task_id,))
    def add(self, description, due_date=None, priority='medium', status='todo', project_id=None, *, notes=''):
        desc,due,pri,stat=self.validate(description,due_date,priority,status)
        notes=self.validate_notes(notes);stamp=now()
        with self.connection() as db:
            self.check_project(db,project_id)
            task_id=db.execute('INSERT INTO tasks(description,due_date,priority,status,created_at,updated_at,completed_at,project_id) VALUES (?,?,?,?,?,?,?,?)',(desc,due,pri,stat,stamp,stamp,stamp if stat=='done' else None,project_id)).lastrowid
            self.write_notes(db,task_id,notes)
            return task_id
    def get(self, task_id):
        with self.connection() as db:
            row=db.execute(PROJECT_SELECT+' WHERE t.id=?',(task_id,)).fetchone()
            if row is None: raise ValueError('Task not found.')
            return dict(row)
    def update(self,task_id,description,due_date=None,priority='medium',status='todo',project_id=_KEEP_PROJECT, *, notes=_KEEP_NOTES):
        desc,due,pri,stat=self.validate(description,due_date,priority,status)
        if notes is not _KEEP_NOTES:notes=self.validate_notes(notes)
        stamp=now()
        with self.connection() as db:
            sql="UPDATE tasks SET description=?,due_date=?,priority=?,status=?,updated_at=?,completed_at=CASE WHEN ?='done' THEN COALESCE(completed_at,?) ELSE NULL END"
            params=[desc,due,pri,stat,stamp,stat,stamp]
            if project_id is not _KEEP_PROJECT:
                self.check_project(db,project_id);sql+=',project_id=?';params.append(project_id)
            cur=db.execute(sql+' WHERE id=? AND archived=0',(*params,task_id))
            if cur.rowcount!=1: raise ValueError('Active task not found.')
            if notes is not _KEEP_NOTES:self.write_notes(db,task_id,notes)
    def set_status(self,task_id,status):
        if status not in STATUSES: raise ValueError('Invalid status.')
        stamp=now()
        with self.connection() as db:
            cur=db.execute("UPDATE tasks SET status=?,updated_at=?,completed_at=CASE WHEN ?='done' THEN COALESCE(completed_at,?) ELSE NULL END WHERE id=? AND archived=0",(status,stamp,status,stamp,task_id))
            if cur.rowcount!=1: raise ValueError('Active task not found.')
    def archive(self,task_id,archived=True):
        with self.connection() as db:
            if db.execute('UPDATE tasks SET archived=?,updated_at=? WHERE id=?',(int(bool(archived)),now(),task_id)).rowcount!=1: raise ValueError('Task not found.')
    def list(self,search='',status='all',priority='all',archived=False,project_id='all',sort='priority',due_filter='all',for_day=None):
        if status not in (*STATUSES,'all','pending') or priority not in (*PRIORITIES,'all') or sort not in SORTS or due_filter not in ('all','overdue','today','upcoming','attention','none'):
            raise ValueError('Invalid filter.')
        sql=PROJECT_SELECT+' WHERE t.archived=?'; params=[int(bool(archived))]
        if status=='pending': sql+=" AND t.status!='done'"
        elif status!='all': sql+=' AND t.status=?';params.append(status)
        if priority!='all':sql+=' AND t.priority=?';params.append(priority)
        if project_id is None:sql+=' AND t.project_id IS NULL'
        elif project_id!='all':
            if type(project_id) is not int:raise ValueError('Invalid project filter.')
            sql+=' AND t.project_id=?';params.append(project_id)
        # Literal substring, not SQL wildcard search.
        if search:
            sql+=" AND (instr(lower(t.description),lower(?))>0 OR instr(lower(COALESCE(p.name,'Unassigned')),lower(?))>0 OR instr(lower(COALESCE(n.notes,'')),lower(?))>0)"
            params.extend([search.strip()]*3)
        if due_filter in ('overdue','today','upcoming','attention'):
            target=day(for_day);cutoff=(date.fromisoformat(target)+timedelta(days=DEADLINE_DAYS)).isoformat()
            sql+=" AND t.status!='done'"
            if due_filter=='overdue':sql+=' AND t.due_date<?';params.append(target)
            elif due_filter=='today':sql+=' AND t.due_date=?';params.append(target)
            elif due_filter=='upcoming':sql+=' AND t.due_date BETWEEN ? AND ?';params.extend((target,cutoff))
            else:sql+=' AND t.due_date<=?';params.append(cutoff)
        elif due_filter=='none':sql+=' AND t.due_date IS NULL'
        with self.connection() as db:return [dict(r) for r in db.execute(sql+' ORDER BY '+SORTS[sort],params)]
    def due_soon(self,for_day=None,unseen=False):
        """Unfinished active tasks due by the next three calendar days, including overdue."""
        target=day(for_day);cutoff=(date.fromisoformat(target)+timedelta(days=DEADLINE_DAYS)).isoformat()
        sql=PROJECT_SELECT+" WHERE t.archived=0 AND t.status!='done' AND t.due_date<=?"
        params=[cutoff]
        if unseen:
            sql+=" AND NOT EXISTS (SELECT 1 FROM deadline_notices n WHERE n.task_id=t.id AND n.due_date=t.due_date AND n.notice_date=?)";params.append(target)
        with self.connection() as db:return [dict(r) for r in db.execute(sql+' ORDER BY '+SORTS['due_date'],params)]
    def mark_deadlines_shown(self,tasks,for_day=None):
        target=day(for_day)
        with self.connection() as db:
            db.executemany("INSERT OR IGNORE INTO deadline_notices(task_id,due_date,notice_date) SELECT id,due_date,? FROM tasks WHERE id=? AND due_date=? AND archived=0 AND status!='done'",[(target,t['id'],t['due_date']) for t in tasks if t.get('due_date')])
            db.execute('DELETE FROM deadline_notices WHERE notice_date<?',((date.fromisoformat(target)-timedelta(days=30)).isoformat(),))
    def stats(self, for_day=None):
        today=day(for_day)
        with self.connection() as db:
            row=db.execute("SELECT count(*) total, count(CASE WHEN status!='done' THEN 1 END) pending, count(CASE WHEN status='done' THEN 1 END) done, count(CASE WHEN status!='done' AND due_date<? THEN 1 END) overdue FROM tasks WHERE archived=0",(today,)).fetchone()
            return dict(row)
    def reminder_state(self, for_day, morning=True, evening=True):
        """Single read transaction: morning handled (saved or skipped), unhandled review for the requested date."""
        target=day(for_day)
        if not morning and not evening: return True, None
        with self.connection() as db:
            db.execute('BEGIN')
            saved=not morning or db.execute('SELECT 1 FROM daily_plans WHERE plan_date=?',(target,)).fetchone() is not None
            skips=db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='reminder_skips'").fetchone()
            if skips and morning and not saved:saved=db.execute("SELECT 1 FROM reminder_skips WHERE event='morning' AND reminder_date=?",(target,)).fetchone() is not None
            query="SELECT review_date FROM reminder_reviews WHERE saved_at IS NULL AND review_date=?"
            if skips:query+=" AND NOT EXISTS (SELECT 1 FROM reminder_skips WHERE event='evening' AND reminder_date=review_date)"
            if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='reminder_review_deferrals'").fetchone():query+=" AND NOT EXISTS (SELECT 1 FROM reminder_review_deferrals d WHERE d.review_date=reminder_reviews.review_date)"
            pending=db.execute(query,(target,)).fetchone() if evening else None
            return saved, pending[0] if pending else None
    def plan(self,for_day=None):
        target=day(for_day)
        with self.connection() as db:
            db.execute('BEGIN')
            p=db.execute('SELECT * FROM daily_plans WHERE plan_date=?',(target,)).fetchone()
            if p is None:return None
            result=dict(p);result['tasks']=[dict(r) for r in db.execute("SELECT t.*,i.rank,COALESCE(p.name,'Unassigned') AS project_name,COALESCE(n.notes,'') AS notes FROM daily_plan_items i JOIN tasks t ON t.id=i.task_id LEFT JOIN projects p ON p.id=t.project_id LEFT JOIN task_notes n ON n.task_id=t.id WHERE i.plan_date=? ORDER BY i.rank",(target,))];return result
    def save_plan(self,ids,limit=3,for_day=None):
        target=day(for_day);ids=list(ids)
        if type(limit) is not int or limit not in (3,5):raise ValueError('Choose top 3 or top 5.')
        if any(type(i) is not int or i<=0 for i in ids) or len(ids)!=len(set(ids)) or len(ids)>limit:raise ValueError('Select unique tasks within the plan limit.')
        with self.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            ordered=[]
            if ids:
                slots=','.join('?' for _ in ids)
                rows=db.execute(f'SELECT id,status,archived FROM tasks WHERE id IN ({slots}) ORDER BY '+ORDER,ids).fetchall()
                existing={r[0] for r in db.execute('SELECT task_id FROM daily_plan_items WHERE plan_date=?',(target,))}
                if len(rows)!=len(ids) or any((r['archived'] or r['status']=='done') and r['id'] not in existing for r in rows):raise ValueError('New selections must be active, unfinished tasks.')
                ordered=[r['id'] for r in rows]
            db.execute('INSERT INTO daily_plans VALUES(?,?,?) ON CONFLICT(plan_date) DO UPDATE SET task_limit=excluded.task_limit,confirmed_at=excluded.confirmed_at',(target,limit,now()))
            db.execute('DELETE FROM daily_plan_items WHERE plan_date=?',(target,))
            db.executemany('INSERT INTO daily_plan_items VALUES(?,?,?)',[(target,i,r) for r,i in enumerate(ordered,1)])
        return self.plan(target)
    def suggest(self,limit=3):
        if limit not in (3,5):raise ValueError('Choose top 3 or 5.')
        return self.list(status='pending')[:limit]
