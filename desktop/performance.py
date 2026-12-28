"""Persisted fair rotation and event-owned presentation."""
import json,random
from pathlib import Path
from .comedy import atomic_json
from .duo import SCENES,GROUPS

GROGU_CONTEXT={0:'entertainment',1:'entertainment',2:'entertainment',3:'entertainment',4:'movement',5:'movement',6:'evening',7:'morning',8:'entertainment',9:'water',10:'evening',11:'celebration',12:'evening'}
TITLES={'water':'Water reminder','movement':'Walking & stretching','morning':'Morning task planning','evening':'Evening task review','deadline':'Upcoming deadlines','celebration':'Task completed','entertainment':'Just for fun'}

class PerformanceRotation:
    def __init__(self,path,seed=None):
        self.path=Path(path);self.rng=random.Random(seed) if seed is not None else random.SystemRandom();self.history={}
        try:
            if self.path.stat().st_size<=65536:
                obj=json.loads(self.path.read_text(encoding='utf-8'))
                if isinstance(obj,dict):
                    self.history={k:list(dict.fromkeys(v))[-100:] for k,v in obj.items() if isinstance(k,str) and isinstance(v,list) and all(isinstance(x,str) for x in v)}
        except (OSError,ValueError,TypeError):pass
    def pick(self,key,options,preferred=()):
        pool=list(dict.fromkeys(options))
        if not pool:raise ValueError('Empty performance pool')
        seen=[v for v in self.history.get(key,[]) if v in pool]
        unused=[v for v in pool if v not in seen]
        if unused:
            # Prefer contextual clips if available, but never reset the bag early.
            matching=[v for v in unused if v in preferred]
            value=self.rng.choice(matching or unused)
        else:
            value=self.rng.choice([v for v in pool if v!=seen[-1]] or pool)
            seen=[]
        self.history[key]=[v for v in seen if v!=value]+[value]
        atomic_json(self.path,self.history)
        return value
    def character(self,selected,event):
        return self.pick('character:'+event,('spider','grogu','duo')) if selected=='random' else selected
    def speed(self,selected):
        return self.pick('speed',('1','2','0.5')) if selected=='auto' else selected
    def spider(self,selected,skills):
        return self.pick('spider',tuple(k for k in skills if k!='random')) if selected=='random' else selected
    def grogu(self,selected,event,preview=False):
        if selected!='auto':return int(selected)
        # Full 13-skill cycle, with contextual preference where possible.
        return int(self.pick('grogu',tuple(str(i) for i in GROGU_CONTEXT),tuple(str(i) for i,e in GROGU_CONTEXT.items() if e==event)))
    def duo(self,event,selected='auto'):
        # Scheduled reminders cannot use an unrelated story. An explicit
        # manual skill preview is handled by Host before this method.
        pool=GROUPS.get(event,list(SCENES))
        if selected in pool:return selected
        return self.pick('duo:'+event,pool)
