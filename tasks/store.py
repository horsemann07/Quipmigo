"""Local, versioned SQLite task store. No Qt or network dependencies."""
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path
import sqlite3

PRIORITIES = {'high': 'High', 'medium': 'Medium', 'low': 'Low'}
STATUSES = {'todo': 'To do', 'in_progress': 'In progress', 'done': 'Completed'}
ORDER = "CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, due_date IS NULL, due_date, id"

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
            if version not in (0, 1): raise RuntimeError('Unsupported task database version; do not overwrite it.')
            if version == 0:
                for statement in (
                    """CREATE TABLE tasks(id INTEGER PRIMARY KEY, description TEXT NOT NULL CHECK(length(description) BETWEEN 1 AND 500), due_date TEXT, priority TEXT NOT NULL CHECK(priority IN ('high','medium','low')), status TEXT NOT NULL CHECK(status IN ('todo','in_progress','done')), archived INTEGER NOT NULL DEFAULT 0 CHECK(archived IN (0,1)), created_at TEXT NOT NULL, updated_at TEXT NOT NULL, completed_at TEXT)""",
                    "CREATE INDEX tasks_active ON tasks(archived,status,priority,due_date)",
                    "CREATE TABLE daily_plans(plan_date TEXT PRIMARY KEY, task_limit INTEGER NOT NULL CHECK(task_limit IN (3,5)), confirmed_at TEXT NOT NULL)",
                    "CREATE TABLE daily_plan_items(plan_date TEXT NOT NULL REFERENCES daily_plans(plan_date) ON DELETE CASCADE, task_id INTEGER NOT NULL REFERENCES tasks(id), rank INTEGER NOT NULL CHECK(rank BETWEEN 1 AND 5), PRIMARY KEY(plan_date,task_id), UNIQUE(plan_date,rank))",
                    'PRAGMA user_version=1',
                ): db.execute(statement)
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
    def add(self, description, due_date=None, priority='medium', status='todo'):
        desc,due,pri,stat=self.validate(description,due_date,priority,status)
        stamp=now()
        with self.connection() as db:
            return db.execute('INSERT INTO tasks(description,due_date,priority,status,created_at,updated_at,completed_at) VALUES (?,?,?,?,?,?,?)',(desc,due,pri,stat,stamp,stamp,stamp if stat=='done' else None)).lastrowid
    def get(self, task_id):
        with self.connection() as db:
            row=db.execute('SELECT * FROM tasks WHERE id=?',(task_id,)).fetchone()
            if row is None: raise ValueError('Task not found.')
            return dict(row)
    def update(self,task_id,description,due_date=None,priority='medium',status='todo'):
        desc,due,pri,stat=self.validate(description,due_date,priority,status)
        stamp=now()
        with self.connection() as db:
            cur=db.execute("UPDATE tasks SET description=?,due_date=?,priority=?,status=?,updated_at=?,completed_at=CASE WHEN ?='done' THEN COALESCE(completed_at,?) ELSE NULL END WHERE id=? AND archived=0",(desc,due,pri,stat,stamp,stat,stamp,task_id))
            if cur.rowcount!=1: raise ValueError('Active task not found.')
    def set_status(self,task_id,status):
        if status not in STATUSES: raise ValueError('Invalid status.')
        stamp=now()
        with self.connection() as db:
            cur=db.execute("UPDATE tasks SET status=?,updated_at=?,completed_at=CASE WHEN ?='done' THEN COALESCE(completed_at,?) ELSE NULL END WHERE id=? AND archived=0",(status,stamp,status,stamp,task_id))
            if cur.rowcount!=1: raise ValueError('Active task not found.')
    def archive(self,task_id,archived=True):
        with self.connection() as db:
            if db.execute('UPDATE tasks SET archived=?,updated_at=? WHERE id=?',(int(bool(archived)),now(),task_id)).rowcount!=1: raise ValueError('Task not found.')
    def list(self,search='',status='all',priority='all',archived=False):
        if status not in (*STATUSES,'all','pending') or priority not in (*PRIORITIES,'all'): raise ValueError('Invalid filter.')
        sql='SELECT * FROM tasks WHERE archived=?'; params=[int(bool(archived))]
        if status=='pending': sql+=" AND status!='done'"
        elif status!='all': sql+=' AND status=?';params.append(status)
        if priority!='all':sql+=' AND priority=?';params.append(priority)
        # Literal substring, not SQL wildcard search.
        if search:sql+=' AND instr(lower(description),lower(?))>0';params.append(search.strip())
        with self.connection() as db:return [dict(r) for r in db.execute(sql+' ORDER BY '+ORDER,params)]
    def stats(self, for_day=None):
        today=day(for_day)
        with self.connection() as db:
            row=db.execute("SELECT count(*) total, count(CASE WHEN status!='done' THEN 1 END) pending, count(CASE WHEN status='done' THEN 1 END) done, count(CASE WHEN status!='done' AND due_date<? THEN 1 END) overdue FROM tasks WHERE archived=0",(today,)).fetchone()
            return dict(row)
    def reminder_state(self, for_day, morning=True, evening=True):
        """Single read transaction: morning handled (saved or skipped), oldest unhandled review date."""
        target=day(for_day)
        if not morning and not evening: return True, None
        with self.connection() as db:
            db.execute('BEGIN')
            saved=not morning or db.execute('SELECT 1 FROM daily_plans WHERE plan_date=?',(target,)).fetchone() is not None
            skips=db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='reminder_skips'").fetchone()
            if skips and morning and not saved:saved=db.execute("SELECT 1 FROM reminder_skips WHERE event='morning' AND reminder_date=?",(target,)).fetchone() is not None
            query="SELECT review_date FROM reminder_reviews WHERE saved_at IS NULL"
            if skips:query+=" AND NOT EXISTS (SELECT 1 FROM reminder_skips WHERE event='evening' AND reminder_date=review_date)"
            pending=db.execute(query+' ORDER BY review_date LIMIT 1').fetchone() if evening else None
            return saved, pending[0] if pending else None
    def plan(self,for_day=None):
        target=day(for_day)
        with self.connection() as db:
            db.execute('BEGIN')
            p=db.execute('SELECT * FROM daily_plans WHERE plan_date=?',(target,)).fetchone()
            if p is None:return None
            result=dict(p);result['tasks']=[dict(r) for r in db.execute('SELECT t.*,i.rank FROM daily_plan_items i JOIN tasks t ON t.id=i.task_id WHERE i.plan_date=? ORDER BY i.rank',(target,))];return result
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
