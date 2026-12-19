"""Local, user-confirmed water log. Amounts are measured in integer mL."""
from uuid import uuid4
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

class HydrationStore:
    def __init__(self,tasks):
        self.tasks=tasks

    def record(self, amount_ml, for_day=None, receipt=None):
        if type(amount_ml) is not int or not MIN_SERVING_ML <= amount_ml <= MAX_SERVING_ML:
            raise ValueError('Enter a valid water amount in mL.')
        key=receipt if receipt is not None else uuid4().hex
        if not isinstance(key,str) or not 1 <= len(key) <= 80:
            raise ValueError('Invalid water entry ID.')
        with self.tasks.connection() as db:
            return db.execute('INSERT OR IGNORE INTO water_log(receipt,log_date,amount_ml,logged_at) VALUES (?,?,?,?)',
                              (key,day(for_day),amount_ml,now())).rowcount==1

    def summary(self,for_day=None):
        with self.tasks.connection() as db:
            return dict(db.execute('SELECT COALESCE(SUM(amount_ml),0) AS total_ml, count(*) AS entries FROM water_log WHERE log_date=?',
                                   (day(for_day),)).fetchone())

    def undo_last(self,for_day=None):
        with self.tasks.connection() as db:
            return db.execute('DELETE FROM water_log WHERE id=(SELECT id FROM water_log WHERE log_date=? ORDER BY id DESC LIMIT 1)',
                              (day(for_day),)).rowcount==1
