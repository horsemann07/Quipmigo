"""Local, user-confirmed water log. Amounts are measured in integer mL."""
from uuid import uuid4
from dataclasses import dataclass
from .store import day, now

DEFAULT_SERVING_ML = 250
MIN_SERVING_ML = 1
MAX_SERVING_ML = 2000

def liters(ml):
    """Exact decimal representation without floating point or trailing zeros."""
    whole, remainder = divmod(ml, 1000)
    return str(whole) + ('.' + f'{remainder:03d}'.rstrip('0') if remainder else '')

def water_label(ml):
    return f'{liters(ml)} L · {ml:,} mL'

def bottle_level(ml):
    """One-litre visual scale, not an intake target. Exact multiples show full."""
    return (ml % 1000 or 1000) / 1000 if ml > 0 else 0.0

@dataclass(frozen=True)
class WaterRecord:
    inserted: bool
    total_ml: int
    milestone_ml: int = 0

class HydrationStore:
    def __init__(self,tasks):
        self.tasks=tasks
        with tasks.connection() as db:
            db.execute("CREATE TABLE IF NOT EXISTS water_milestones(log_date TEXT NOT NULL, milestone_ml INTEGER NOT NULL, PRIMARY KEY(log_date,milestone_ml))")

    def record(self, amount_ml, for_day=None, receipt=None):
        return self.record_with_milestone(amount_ml, for_day, receipt).inserted

    def record_with_milestone(self, amount_ml, for_day=None, receipt=None):
        """Atomically record a serving and claim newly crossed milestones.
        Claims survive undo/restart so the same milestone cannot fire twice.
        """
        if type(amount_ml) is not int or not MIN_SERVING_ML <= amount_ml <= MAX_SERVING_ML:
            raise ValueError('Enter a valid water amount in mL.')
        key=receipt if receipt is not None else uuid4().hex
        if not isinstance(key,str) or not 1 <= len(key) <= 80:
            raise ValueError('Invalid water entry ID.')
        target=day(for_day)
        with self.tasks.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            before=db.execute('SELECT COALESCE(SUM(amount_ml),0) FROM water_log WHERE log_date=?',(target,)).fetchone()[0]
            inserted=db.execute('INSERT OR IGNORE INTO water_log(receipt,log_date,amount_ml,logged_at) VALUES (?,?,?,?)',
                                (key,target,amount_ml,now())).rowcount==1
            after=before+amount_ml if inserted else before
            reached=0
            if inserted:
                for ml in range((before//1000+1)*1000,after+1,1000):
                    if db.execute('INSERT OR IGNORE INTO water_milestones VALUES (?,?)',(target,ml)).rowcount:
                        reached=ml
            return WaterRecord(inserted,after,reached)

    def summary(self,for_day=None):
        with self.tasks.connection() as db:
            return dict(db.execute('SELECT COALESCE(SUM(amount_ml),0) AS total_ml, count(*) AS entries FROM water_log WHERE log_date=?',
                                   (day(for_day),)).fetchone())

    def undo_last(self,for_day=None):
        with self.tasks.connection() as db:
            return db.execute('DELETE FROM water_log WHERE id=(SELECT id FROM water_log WHERE log_date=? ORDER BY id DESC LIMIT 1)',
                              (day(for_day),)).rowcount==1
