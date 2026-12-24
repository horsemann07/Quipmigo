"""One desktop-owned, durable dialogue rotation shared by overlay and fallback.

Only dialogue IDs are stored; no task data, input history, or network access.
"""
import json
import logging
import os
import random
import tempfile
from pathlib import Path

log = logging.getLogger('quipmigo')
EVENTS = ('water', 'movement', 'morning', 'evening', 'entertainment',
          'done', 'snooze', 'dismiss')


def runtime_bank(path):
    text = Path(path).read_text(encoding='utf-8')
    bank, _ = json.JSONDecoder().raw_decode(text[text.index('BANK=')+5:])
    return [row for row in bank if row.get('character') == 'spider_man']


class DesktopComedy:
    def __init__(self, renderer, history_path, seed=None):
        self.rows = runtime_bank(renderer)
        self.path = Path(history_path)
        self.rng = random.Random(seed)
        self.history = {}
        self.snoozes = {}
        try:
            if self.path.stat().st_size <= 128 * 1024:
                data = json.loads(self.path.read_text(encoding='utf-8'))
                if isinstance(data, dict):
                    for event in EVENTS:
                        valid = {r['id'] for r in self.rows if r['event'] == event}
                        seen = data.get(event, [])
                        if isinstance(seen, list):
                            # Preserve most recent occurrence of each valid ID.
                            self.history[event] = list(dict.fromkeys(
                                x for x in reversed(seen)
                                if isinstance(x, str) and x in valid))[::-1]
        except (OSError, ValueError, TypeError):
            pass

    def save(self):
        name = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8',
                                             dir=self.path.parent, delete=False) as f:
                name = f.name
                json.dump(self.history, f, separators=(',', ':'))
                f.flush()
                os.fsync(f.fileno())
            os.replace(name, self.path)
        except OSError:
            # Keep rotation in memory even if local storage is temporarily unwritable.
            log.warning('Could not persist comedy rotation; continuing in memory')
        finally:
            if name and os.path.exists(name):
                try:
                    os.unlink(name)
                except OSError:
                    pass

    def pick(self, event, language='all', humour='all', source_event=None):
        if event not in EVENTS or language not in ('all','en','hi-Latn') or humour not in ('smart','all','friendly','savage'):
            raise ValueError('Invalid dialogue filter')
        pool = [r for r in self.rows if r['event'] == event
                and (language == 'all' or r['language'] == language)
                and (humour in ('smart','all') or r['level'] == humour)]
        if not pool:
            raise ValueError('No matching dialogue')
        if source_event:
            self.snoozes[source_event] = self.snoozes.get(source_event, 0) + 1 if event == 'snooze' else 0
            if event == 'snooze' and self.snoozes[source_event] >= 2 and humour in ('all','savage'):
                pool = [r for r in pool if r['level'] == 'savage'] or pool
        seen = self.history.get(event, [])
        positions = {key: index for index, key in enumerate(seen)}
        unused = [r for r in pool if r['id'] not in positions]
        # A random order for the first pass, then oldest first. Never reset the
        # whole bag at the cycle boundary (which could repeat recent jokes).
        if unused and humour == 'smart':
            # Diversify style, tone and language using recent event-specific
            # dialogue, without narrowing the available pool permanently.
            by_id = {r['id']: r for r in self.rows if r['event'] == event}
            recent = [by_id[x] for x in seen[-6:] if x in by_id]
            def score(r):
                return sum((i+1)*sum(r[k]==old[k] for k in ('style','level','language'))
                           for i,old in enumerate(recent))
            best = min(map(score,unused))
            unused = [r for r in unused if score(r)==best]
        row = self.rng.choice(unused) if unused else min(pool, key=lambda r: positions[r['id']])
        self.history[event] = [x for x in seen if x != row['id']] + [row['id']]
        self.save()
        return row
