"""Repeatable synthetic comparison; no real task records accessed."""
import sys,tempfile,time,statistics,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tasks.store import TaskStore
from tasks.reminders import ReviewStore
from desktop.release import verify_runtime
from desktop.core import ROOT

def measure(fn, n=200):
    values=[]
    for _ in range(n):
        start=time.perf_counter_ns();fn();values.append((time.perf_counter_ns()-start)/1e6)
    return {'median_ms':round(statistics.median(values),4),'p95_ms':round(sorted(values)[int(.95*n)-1],4)}
with tempfile.TemporaryDirectory() as tmp:
    t=TaskStore(Path(tmp)/'test.db');r=ReviewStore(t)
    ids=[t.add(f'Synthetic task {i}',priority=('high','medium','low')[i%3]) for i in range(1000)]
    date='2026-12-17';t.save_plan(ids[:5],5,date);r.request(date,'shutdown')
    old=lambda:(t.plan(date) is not None,r.pending())
    new=lambda:t.reminder_state(date)
    assert old()==new()
    print(json.dumps({'scope':'Synthetic local SQLite only; 1000 tasks; 200 iterations per query method. Not Windows CPU/GPU/RAM.', 'previous_query_pattern':measure(old),'v0.9_query_pattern':measure(new),'integrity_check':measure(lambda:verify_runtime(ROOT),20)},indent=2))
