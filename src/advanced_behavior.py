"""Offline, filtered shuffle with atomic single-process history persistence."""
import json, os, random, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BANK=json.loads((ROOT/'assets/dialogue_bank.json').read_text(encoding='utf-8'))
class DialogueSelector:
    def __init__(self,history_path=None,seed=None):
        self.path=Path(history_path) if history_path else None;self.rng=random.Random(seed);self.history={}
        if self.path:
            try:
                data=json.loads(self.path.read_text(encoding='utf-8'))
                if isinstance(data,dict):self.history={k:[x for x in v if isinstance(x,str)][-1024:] for k,v in data.items() if isinstance(v,list)}
            except (OSError,ValueError):pass
    def save(self):
        if not self.path:return
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=self.path.parent,delete=False) as f:
            json.dump(self.history,f); name=f.name
        try:os.replace(name,self.path)
        finally:
            if os.path.exists(name):os.unlink(name)
    def pick(self,character,event,language='all',level='all',snoozes=0):
        if language not in ('all','en','hi-Latn') or level not in ('all','friendly','savage'):raise ValueError('Unsupported filter')
        pool=[x for x in BANK if x['character']==character and x['event']==event and (language=='all' or x['language']==language) and (level=='all' or x['level']==level)]
        if not pool:raise ValueError('No matching dialogue')
        if event=='snooze' and snoozes>=2 and level!='friendly':pool=[x for x in pool if x['level']=='savage'] or pool
        key=f'{character}:{event}';seen=self.history.get(key,[]);ids={x['id'] for x in pool}
        choices=[x for x in pool if x['id'] not in seen]
        if not choices:
            choices=[x for x in pool if not seen or x['id']!=seen[-1]] or pool
            seen=[x for x in seen if x not in ids]
        line=self.rng.choice(choices);seen=[x for x in seen if x!=line['id']]+[line['id']]
        self.history[key]=seen[-1024:];self.save();return line
    def clear(self):self.history={};self.save()
