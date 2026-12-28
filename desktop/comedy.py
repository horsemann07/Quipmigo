"""Single desktop-owned comedy selection, with a global seven-day cooldown."""
import hashlib,json,logging,math,os,random,re,tempfile,time,unicodedata
from pathlib import Path
log=logging.getLogger('quipmigo')
EVENTS=('water','movement','morning','evening','entertainment','done','snooze','dismiss')
WEEK=7*24*3600
NEUTRAL={
 'water':('Time for a water break.','Paani ka break le lo.'),
 'movement':('Time to walk or stretch.','Thoda chal lo ya stretch kar lo.'),
 'morning':('Choose today’s priorities.','Aaj ke zaroori kaam chun lo.'),
 'evening':('Review your day when you are ready.','Aaj ke kaam review kar lo.'),
 'entertainment':('Taking a little break.','Chhota sa break le lo.'),
 'done':('Done.','Ho gaya.'),
 'snooze':('Reminder postponed.','Reminder thodi der baad aayega.'),
 'dismiss':('Reminder dismissed.','Reminder band kar diya.'),
}
def runtime_bank(path):
    text=Path(path).read_text(encoding='utf-8')
    bank,_=json.JSONDecoder().raw_decode(text[text.index('BANK=')+5:])
    return [r for r in bank if r.get('character')=='spider_man']

def fingerprint(text):
    normalized=unicodedata.normalize('NFKC',text).casefold()
    return hashlib.sha256(' '.join(re.findall(r'\w+',normalized)).encode()).hexdigest()

def atomic_json(path,data):
    path=Path(path);name=None
    try:
        path.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
            name=f.name;json.dump(data,f,separators=(',',':'));f.flush();os.fsync(f.fileno())
        os.replace(name,path);return True
    except OSError:
        log.warning('Could not save performance history; continuing in memory');return False
    finally:
        if name and os.path.exists(name):
            try:os.unlink(name)
            except OSError:pass

class DesktopComedy:
    def __init__(self,renderer,history_path,seed=None,clock=None):
        self.rows=runtime_bank(renderer);self.path=Path(history_path)
        self.rng=random.Random(seed) if seed is not None else random.SystemRandom()
        self.clock=clock or time.time;self.history={};self.recent={};self.snoozes={}
        self.keys={r['id']:fingerprint(r['text']) for r in self.rows}
        now=self.clock()
        try:
            if self.path.stat().st_size>1024*1024:return
            data=json.loads(self.path.read_text(encoding='utf-8'))
            if not isinstance(data,dict):return
            if data.get('version')==2:
                seen=data.get('seen',{})
                if isinstance(seen,dict):
                    self.history={k:t for k,t in seen.items() if isinstance(k,str) and len(k)==64 and type(t) in (int,float) and math.isfinite(t) and t>now-WEEK}
            else:
                # Old format stored IDs but not dates. Treat all known IDs as recent,
                # conservatively, and persist that migration immediately.
                for event in EVENTS:
                    ids=data.get(event,[])
                    if isinstance(ids,list):
                        for i in ids:
                            if isinstance(i,str) and i in self.keys:self.history[self.keys[i]]=now
                self.save()
        except (OSError,ValueError,TypeError):pass

    def save(self):
        return atomic_json(self.path,{'version':2,'seen':self.history})

    def pick(self,event,language='all',humour='all',source_event=None,category=None):
        if event not in EVENTS or language not in ('all','en','hi-Latn') or humour not in ('smart','all','friendly','savage'):
            raise ValueError('Invalid dialogue filter')
        now=self.clock()
        self.history={key:t for key,t in self.history.items() if t>now-WEEK}
        pool=[r for r in self.rows if r['event']==event and (language=='all' or r['language']==language) and (humour in ('smart','all') or r['level']==humour)]
        if category:pool=[r for r in pool if r.get('category')==category]
        unused=[r for r in pool if self.keys[r['id']] not in self.history]
        def neutral():
            # Never substitute another joke, violate a manual filter or repeat
            # a recent one. Neutral reminder text is not a comedy entry.
            lang=self.rng.choice(('en','hi-Latn')) if language=='all' else language
            return {'id':None,'text':NEUTRAL[event][lang=='hi-Latn'],'event':event,'language':lang,'level':'friendly' if humour in ('all','smart') else humour,'style':'neutral','neutral':True}
        if not unused:return neutral()
        # Broad automatic selection: balance language, humour and style, then
        # randomly choose within the least recently represented candidates.
        recent=self.recent.get(event,[])
        if humour=='smart' and recent:
            def score(r):
                return sum((i+1)*sum(r.get(k)==old.get(k) for k in ('language','level','style')) for i,old in enumerate(recent))
            best=min(map(score,unused));unused=[r for r in unused if score(r)==best]
        row=self.rng.choice(unused)
        self.history[self.keys[row['id']]]=now
        self.recent[event]=(recent+[row])[-6:]
        if not self.save():return neutral()
        return row
