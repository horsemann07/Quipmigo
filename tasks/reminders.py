"""Platform-neutral reminder scheduling and durable daily review queue."""
from dataclasses import dataclass
from datetime import datetime
import json
from .store import day, now
from desktop.core import EVENING_SESSION_TRIGGERS

@dataclass(frozen=True)
class Reminder:
    event: str
    date: str = ''

class Scheduler:
    """Active-use timers; no catch-up burst after sleep, no keyboard content."""
    def __init__(self):
        self.last = None
        self.water = self.movement = 0.0
        self.snoozes = {}
        self.retry = {}
        self.locked = False
        self.day = None
        self.inflight = None
        self.startup_at = None
        self.unlock_at = None
        self.resume_at = None
        self.unlock_pending = False
    @staticmethod
    def after_time(local,clock):
        return local.strftime('%H:%M') >= clock
    def observe_session(self,local):
        if self.startup_at is None:self.startup_at=local
        if self.unlock_pending:self.unlock_at=local;self.unlock_pending=False
        if self.day is None:self.day=local.date().isoformat()
    def morning_armed(self,local,settings):
        selected=settings.morning_triggers
        if 'time' in selected:return True
        return any(kind in selected and stamp is not None and stamp.date()==local.date()
                   for kind,stamp in (('startup',self.startup_at),('unlock',self.unlock_at),('resume',self.resume_at)))
    def morning_due(self,local,settings):
        return self.morning_armed(local,settings) and self.after_time(local,settings.morning_time)
    def evening_active_reason(self,local,settings):
        if not settings.evening_enabled or not self.after_time(local,settings.evening_time):return None
        # A sign-in, unlock or resume must never arm a new evening review.
        # Pending reviews already queued at a prior end-of-session remain durable.
        return 'time' if 'time' in settings.evening_triggers else None
    def resumed(self,local):
        self.resume_at=local;self.last=None;self.movement=0.0
    def session(self, locked, local=None):
        self.locked = locked
        self.last = None
        if not locked:
            self.day = None
            self.unlock_at=local
            self.unlock_pending=local is None
        if locked: self.movement = 0
    def tick(self, monotonic, local, idle, settings, plan_saved, review_date=None, blocked=False, morning_skipped=False):
        date = local.date().isoformat()
        self.observe_session(local)
        dt = monotonic-self.last if self.last is not None else 0
        self.last = monotonic
        if dt < 0 or dt > 30:
            self.movement = 0
            dt = 0
        if self.locked or idle is None or idle >= 300:
            self.movement = 0
            return None
        if self.day is None:
            self.day = date
        # Keep only pending cooldowns; avoid growth over long-running sessions.
        self.retry = {k:v for k,v in self.retry.items() if v>monotonic and (k.event != 'morning' or k.date == date)}
        for key in ('water','movement'):
            if getattr(settings,key+'_enabled'):
                setattr(self,key,getattr(self,key)+dt)
                if key in self.snoozes:self.snoozes[key]=max(0,self.snoozes[key]-dt)
        if blocked or self.inflight: return None
        candidates = []
        if settings.evening_enabled and review_date: candidates.append(Reminder('evening',review_date))
        if settings.morning_enabled and self.morning_due(local,settings) and not plan_saved and not morning_skipped: candidates.append(Reminder('morning',date))
        for key,enabled,elapsed,mins in [('water',settings.water_enabled,self.water,settings.water_minutes),('movement',settings.movement_enabled,self.movement,settings.movement_minutes)]:
            if enabled and (self.snoozes.get(key,1)<=0 or (key not in self.snoozes and elapsed>=mins*60)):
                candidates.append(Reminder(key))
        for item in candidates:
            if monotonic>=self.retry.get(item,0): return item
        return None
    def reset_timer(self,event):
        if event not in ('water','movement'):raise ValueError('Only interval timers can be reset')
        setattr(self,event,0.0);self.snoozes.pop(event,None);self.retry.pop(Reminder(event),None)
    def remaining(self,event,settings):
        if event not in ('water','movement'):raise ValueError('Unknown interval')
        return max(0,self.snoozes.get(event,getattr(settings,event+'_minutes')*60-getattr(self,event)))
    def started(self,item): self.inflight = item
    def response(self,action,monotonic,snooze_minutes=5):
        item=self.inflight
        if not item:return None
        self.inflight=None
        if item.event in ('water','movement'):
            setattr(self,item.event,0)
            self.snoozes.pop(item.event,None)
            if action=='snooze':self.snoozes[item.event]=snooze_minutes*60
        else:
            self.retry[item]=monotonic+(snooze_minutes*60 if action=='snooze' else 600)
        return item
    def interrupted(self,monotonic):
        if self.inflight:
            self.retry[self.inflight]=monotonic+60
            self.inflight=None
    @staticmethod
    def should_review(local,kind,settings):
        return settings.evening_enabled and kind in settings.evening_triggers and kind in EVENING_SESSION_TRIGGERS and Scheduler.after_time(local,settings.evening_time)

class ReviewStore:
    """Additive table in existing task DB. Pending rows survive process exit."""
    def __init__(self,tasks):
        self.tasks=tasks
        with tasks.connection() as db:
            db.execute("CREATE TABLE IF NOT EXISTS reminder_skips (event TEXT NOT NULL CHECK(event IN ('morning','evening')), reminder_date TEXT NOT NULL, skipped_at TEXT NOT NULL, PRIMARY KEY(event, reminder_date))")
            db.execute('CREATE TABLE IF NOT EXISTS reminder_last_shown (event TEXT PRIMARY KEY, shown_at TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS reminder_reviews (review_date TEXT PRIMARY KEY, reason TEXT NOT NULL, requested_at TEXT NOT NULL, saved_at TEXT, items_json TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS reminder_review_deferrals (review_date TEXT PRIMARY KEY, deferred_at TEXT NOT NULL)')
    def skip(self,event,for_day):
        """Acknowledge a daily reminder without completing a task or saving a plan/review."""
        if event not in ('morning','evening'):raise ValueError('Only daily reminders can be skipped')
        target=day(for_day)
        with self.tasks.connection() as db:
            db.execute('INSERT OR IGNORE INTO reminder_skips VALUES(?,?,?)',(event,target,now()))
            if event=='evening':db.execute('DELETE FROM reminder_review_deferrals WHERE review_date=?',(target,))
    def record_shown(self,event):
        if event not in ('water','movement','morning','evening'):raise ValueError('Unknown reminder')
        with self.tasks.connection() as db:
            db.execute('INSERT INTO reminder_last_shown VALUES(?,?) ON CONFLICT(event) DO UPDATE SET shown_at=excluded.shown_at',(event,now()))
    def overview(self,for_day):
        target=day(for_day)
        with self.tasks.connection() as db:
            db.execute('BEGIN')
            plan=db.execute('SELECT confirmed_at FROM daily_plans WHERE plan_date=?',(target,)).fetchone()
            review=db.execute('SELECT saved_at FROM reminder_reviews WHERE review_date=?',(target,)).fetchone()
            pending=db.execute("SELECT review_date FROM reminder_reviews WHERE saved_at IS NULL AND NOT EXISTS (SELECT 1 FROM reminder_review_deferrals d WHERE d.review_date=reminder_reviews.review_date) AND NOT EXISTS (SELECT 1 FROM reminder_skips WHERE event='evening' AND reminder_date=review_date) ORDER BY review_date LIMIT 1").fetchone()
            deferred=db.execute("SELECT d.review_date FROM reminder_review_deferrals d JOIN reminder_reviews r ON d.review_date=r.review_date WHERE r.saved_at IS NULL AND NOT EXISTS (SELECT 1 FROM reminder_skips WHERE event='evening' AND reminder_date=d.review_date) ORDER BY d.review_date LIMIT 1").fetchone()
            last={r['event']:r['shown_at'] for r in db.execute('SELECT event,shown_at FROM reminder_last_shown')}
            skips={r['event'] for r in db.execute('SELECT event FROM reminder_skips WHERE reminder_date=?',(target,))}
            return dict(plan_saved=plan is not None,review_saved=bool(review and review[0]),review_requested=review is not None,morning_skipped='morning' in skips,evening_skipped='evening' in skips,pending_review=pending[0] if pending else None,deferred_review=deferred[0] if deferred else None,last=last)
    def request(self,for_day,reason):
        target=day(for_day)
        # Commit the durable request first; if interrupted during snapshot creation,
        # the next session can still reconstruct the review from the task store.
        with self.tasks.connection() as db:
            inserted=db.execute('INSERT OR IGNORE INTO reminder_reviews VALUES(?,?,?,?,?)',(target,reason,now(),None,'null')).rowcount
        if inserted:
            items=self.items(target)
            with self.tasks.connection() as db:
                db.execute('UPDATE reminder_reviews SET items_json=? WHERE review_date=? AND saved_at IS NULL',(json.dumps(items,ensure_ascii=False),target))
    def pending(self):
        with self.tasks.connection() as db:
            row=db.execute("SELECT review_date FROM reminder_reviews WHERE saved_at IS NULL AND NOT EXISTS (SELECT 1 FROM reminder_review_deferrals d WHERE d.review_date=reminder_reviews.review_date) AND NOT EXISTS (SELECT 1 FROM reminder_skips WHERE event='evening' AND reminder_date=review_date) ORDER BY review_date LIMIT 1").fetchone()
            return row[0] if row else None
    def defer(self,for_day):
        target=day(for_day)
        self.request(target,'manual')
        with self.tasks.connection() as db:
            db.execute("INSERT OR IGNORE INTO reminder_review_deferrals SELECT review_date,? FROM reminder_reviews WHERE review_date=? AND saved_at IS NULL AND NOT EXISTS (SELECT 1 FROM reminder_skips WHERE event='evening' AND reminder_date=review_date)",(now(),target))

    def release_deferred(self):
        """Explicit next lock/sign-out/shutdown (or Review & lock) re-arms reviews."""
        with self.tasks.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            dates=[r[0] for r in db.execute('SELECT review_date FROM reminder_review_deferrals')]
            db.execute('DELETE FROM reminder_review_deferrals')
        return dates

    def get(self,for_day):
        target=day(for_day)
        with self.tasks.connection() as db:
            r=db.execute('SELECT * FROM reminder_reviews WHERE review_date=?',(target,)).fetchone()
            return dict(r) if r else None
    def items(self,for_day):
        target=day(for_day); record=self.get(target)
        if record:
            snapshot=json.loads(record['items_json'])
            if snapshot is not None:return snapshot
        plan=self.tasks.plan(target); selected={t['id']:t for t in plan['tasks']} if plan else {}
        # For a past day do not include newly created tasks. Current day includes pending tasks and today's completions.
        for t in self.tasks.list():
            created=datetime.fromisoformat(t['created_at']).astimezone().date().isoformat()
            if created>target:continue
            completed=datetime.fromisoformat(t['completed_at']).astimezone().date().isoformat() if t['completed_at'] else None
            if t['status']!='done' or completed==target:selected.setdefault(t['id'],t)
        result=[]
        for t in selected.values():
            complete_date=datetime.fromisoformat(t['completed_at']).astimezone().date().isoformat() if t['completed_at'] else None
            result.append(dict(id=t['id'],description=t['description'],project_name=t.get('project_name','Unassigned'),priority=t['priority'],archived=bool(t['archived']),completed=bool(complete_date and complete_date<=target),planned='rank' in t))
        return result
    def add_current_task(self,for_day,task_id):
        """Append a newly created task to today's unsaved snapshot only."""
        target=day(for_day)
        if target!=day():raise ValueError('Historical review cannot be changed')
        t=self.tasks.get(task_id)
        if t['archived']:raise ValueError('Archived task')
        self.request(target,'manual')
        with self.tasks.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT saved_at,items_json FROM reminder_reviews WHERE review_date=?',(target,)).fetchone()
            if not row or row['saved_at']:raise ValueError('Review already saved')
            items=json.loads(row['items_json']) or []
            if task_id not in {i['id'] for i in items}:
                items.append(dict(id=task_id,description=t['description'],project_name=t.get('project_name','Unassigned'),priority=t['priority'],archived=False,completed=t['status']=='done',planned=False))
                db.execute('UPDATE reminder_reviews SET items_json=? WHERE review_date=?',(json.dumps(items,ensure_ascii=False),target))
    def refresh_current_task(self,for_day,task_id):
        """Refresh metadata for an edited task in today's unsaved review."""
        target=day(for_day)
        if target!=day():raise ValueError('Historical review cannot be changed')
        t=self.tasks.get(task_id)
        with self.tasks.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT saved_at,items_json FROM reminder_reviews WHERE review_date=?',(target,)).fetchone()
            if not row or row['saved_at']:raise ValueError('Review already saved')
            items=json.loads(row['items_json']) or []
            for item in items:
                if item['id']==task_id:
                    item.update(description=t['description'],project_name=t.get('project_name','Unassigned'),priority=t['priority'],archived=bool(t['archived']),completed=t['status']=='done')
                    break
            else:raise ValueError('Task is not in this review')
            db.execute('UPDATE reminder_reviews SET items_json=? WHERE review_date=?',(json.dumps(items,ensure_ascii=False),target))
    def save(self,for_day,items,checked):
        target=day(for_day); checked=set(checked); offered={t['id'] for t in items}
        if not checked<=offered:raise ValueError('Unknown review task')
        stamp=now()
        with self.tasks.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            row=db.execute('SELECT saved_at FROM reminder_reviews WHERE review_date=?',(target,)).fetchone()
            if row is None:raise ValueError('Review not requested')
            if row[0]:return
            snapshot=[]
            for t in items:
                completed=t['completed'] or t['id'] in checked
                snapshot.append(dict(t,completed=completed))
                if t['id'] in checked and not t['completed'] and not t['archived']:
                    db.execute("UPDATE tasks SET status='done',updated_at=?,completed_at=COALESCE(completed_at,?) WHERE id=? AND archived=0 AND status!='done'",(stamp,stamp,t['id']))
            db.execute('UPDATE reminder_reviews SET saved_at=?,items_json=? WHERE review_date=?',(stamp,json.dumps(snapshot,ensure_ascii=False),target))
            db.execute('DELETE FROM reminder_review_deferrals WHERE review_date=?',(target,))
