"""Bounded renderer lifecycle and native fallback dialogue."""
import json, random

def decode_snapshot(value):
    try:
        if isinstance(value,str): value=json.loads(value)
        if not isinstance(value,dict) or value.get('mode') not in ('ready','entrance','talk','reaction','exit'): return None
        return value
    except (ValueError,TypeError): return None

def recovery_reason(now,started,last_snapshot,phase,phase_since,speed):
    if now-last_snapshot>8: return 'Renderer stopped reporting status'
    if phase in ('loading','entrance','ready') and now-started>max(15,15/float(speed)): return 'Entrance timed out'
    if phase in ('reaction','exit','responding') and now-phase_since>max(15,15/float(speed)): return 'Exit timed out'
    return None

def fallback_line(path,payload):
    try:
        text=path.read_text(encoding='utf-8'); bank,_=json.JSONDecoder().raw_decode(text[text.index('BANK=')+5:])
        pool=[r for r in bank if r.get('character')=='spider_man' and r.get('event')==payload['event'] and (payload['language']=='all' or r.get('language')==payload['language']) and (payload['humour'] in ('smart','all') or r.get('level')==payload['humour'])]
        if pool: return random.choice(pool)['text']
    except (OSError,ValueError,KeyError,TypeError): pass
    return {'water':'Paani pee le, cactus nahi hai tu.','movement':'Even your chair needs a break from you.','morning':'Uth ja sher, jungle nahi, Excel sheet bula rahi hai.','evening':'Your backlog has its own backlog.','entertainment':'Salary credited. Motivation debited.'}[payload['event']]
