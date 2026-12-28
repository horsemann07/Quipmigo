"""Platform-neutral settings and presentation state, independently testable."""
from dataclasses import dataclass, asdict, fields, field
from pathlib import Path
import json, os, tempfile, sys
VERSION='2.1.0'
ROOT=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parents[1]))
SKILLS={'random':'Automatic', 'swing_left':'Web swing — left to right','swing_right':'Web swing — right to left','upside_down':'Upside-down web descent','hero_drop':'Superhero drop','wall_left':'Left-edge crawl','wall_right':'Right-edge crawl','web_zip':'Web zip','slingshot':'Double-web slingshot','backflip':'Running backflip','peek':'Screen-edge peek','ceiling':'Ceiling crawl','run_slide':'Run and slide','acrobatics':'Acrobatics', **{'web_relay': 'Two-web relay', 'web_rappel': 'Upright web rappel', 'rebound_hops': 'Double rebound jump', 'side_vault': 'Sideways vault', 'tuck_roll': 'Tuck and roll', 'cartwheel': 'Cartwheel entrance', 'dash_salute': 'Dash and salute', 'stretch_arrival': 'Walk and stretch'}}
from .duo import DUO_SKILLS
CHARACTERS={'spider':'Spider-Man','grogu':'Baby Yoda (Grogu)','duo':'Tom & Jerry','random':'Automatic'}
GROGU_SKILLS={'auto':'Automatic',**{str(i):name for i,name in enumerate(('Floating pod entrance','Force levitation','Floating descent','Curious peek','Cute walking','Force jump','Meditation','Mischievous reaction','Cookie break','Water break','Sleep mode','Celebration','Floating exit'))}}
EVENTS={'water':'Water reminder','morning':'Morning task planning','evening':'Evening task review','movement':'Walking / stretching reminder','entertainment':'Just for fun'}
LANGUAGES={'all':'Automatic — English + Hinglish','en':'English','hi-Latn':'Hinglish'}
HUMOURS={'smart':'Automatic — all humour','all':'Mixed comedy','friendly':'Jokes / playful','savage':'Roast / savage'}
SPEEDS={'auto':'Automatic','0.5':'Half speed','1':'Normal','2':'Double speed'}
HOTKEY_MODIFIERS={'Ctrl+Alt':0x0002|0x0001,'Ctrl+Shift':0x0002|0x0004,'Ctrl+Alt+Shift':0x0002|0x0001|0x0004}
HOTKEY_KEYS={**{k:ord(k) for k in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'},**{f'F{i}':0x6F+i for i in range(1,13)}}
DEFAULT_HOTKEY='Ctrl+Alt+T'
MORNING_TRIGGERS=('time','startup','unlock','resume')
EVENING_SESSION_TRIGGERS=('lock','logout','shutdown')
EVENING_TRIGGERS=('time',*EVENING_SESSION_TRIGGERS)
# Recognize these legacy settings only during migration; never trigger from them.
LEGACY_EVENING_TRIGGERS=('startup','unlock','resume')
DEFAULT_MORNING_TIME='10:00'
DEFAULT_EVENING_TIME='19:00'
def valid_clock(value):
 return (isinstance(value,str) and len(value)==5 and value[2]==':' and value[:2].isascii() and value[3:].isascii() and value[:2].isdigit() and value[3:].isdigit() and int(value[:2])<24 and int(value[3:])<60)

def hotkey_parts(chord):
 if not isinstance(chord,str):raise ValueError('Invalid shortcut')
 mod,sep,key=chord.rpartition('+')
 if not sep or mod not in HOTKEY_MODIFIERS or key not in HOTKEY_KEYS:raise ValueError('Invalid shortcut')
 return mod,key
def hotkey_codes(chord):
 mod,key=hotkey_parts(chord);return 0x4000|HOTKEY_MODIFIERS[mod],HOTKEY_KEYS[key]
def response_expired(now,shown_at,seconds):
 return seconds>0 and shown_at is not None and now-shown_at>=seconds
def data_dir():
 return Path(os.environ.get('LOCALAPPDATA',str(Path.home()/'.local/share')))/'Quipmigo'
@dataclass
class Settings:
 theme:str='dark'
 character:str='spider'
 grogu_skill:str='auto'
 duo_skill:str='auto'
 entrance:str='random'
 language:str='all'
 humour:str='smart'
 speed:str='1'
 monitor:str='cursor'
 dnd:bool=False
 fullscreen:bool=True
 response_timeout:int=10
 quick_hotkey:bool=True
 hotkey_chord:str=DEFAULT_HOTKEY
 morning_enabled:bool=True
 evening_enabled:bool=True
 morning_time:str=DEFAULT_MORNING_TIME
 evening_time:str=DEFAULT_EVENING_TIME
 morning_triggers:list[str]=field(default_factory=lambda:['startup','unlock','resume'])
 evening_triggers:list[str]=field(default_factory=lambda:['lock','logout','shutdown'])
 water_celebrations:bool=True
 water_enabled:bool=True
 movement_enabled:bool=True
 water_serving_ml:int=250
 water_minutes:int=30
 movement_minutes:int=60
 snooze_minutes:int=5
 @classmethod
 def load(cls,path):
  try:
   if Path(path).stat().st_size>65536:return cls()
   d=json.loads(Path(path).read_text(encoding='utf-8'))
  except (OSError,ValueError):return cls()
  if not isinstance(d,dict):return cls()
  obj=cls(**{f.name:d[f.name] for f in fields(cls) if f.name in d})
  for key,allowed,default in [('theme',('dark','light'),'dark'),('character',CHARACTERS,'spider'),('grogu_skill',GROGU_SKILLS,'auto'),('duo_skill',DUO_SKILLS,'auto'),('entrance',SKILLS,'random'),('language',LANGUAGES,'all'),('humour',HUMOURS,'smart'),('speed',SPEEDS,'1')]:
   v=getattr(obj,key)
   if not isinstance(v,str) or v not in allowed:setattr(obj,key,default)
  if not isinstance(obj.monitor,str) or len(obj.monitor)>256:obj.monitor='cursor'
  for key,default in [('dnd',False),('fullscreen',True),('quick_hotkey',True),('morning_enabled',True),('evening_enabled',True),('water_enabled',True),('water_celebrations',True),('movement_enabled',True)]:
   if type(getattr(obj,key)) is not bool:setattr(obj,key,default)
  if type(obj.response_timeout) is not int or obj.response_timeout<0:obj.response_timeout=10
  else:obj.response_timeout=min(30,obj.response_timeout)
  try:hotkey_parts(obj.hotkey_chord)
  except ValueError:obj.hotkey_chord=DEFAULT_HOTKEY
  for key,default,lo,hi in [('water_serving_ml',250,1,2000),('water_minutes',30,1,180),('movement_minutes',60,1,240),('snooze_minutes',5,1,30)]:
   v=getattr(obj,key)
   if type(v) is not int or not lo<=v<=hi:setattr(obj,key,default)
  defaults=cls()
  for key in ('morning_time','evening_time'):
   if not valid_clock(getattr(obj,key)):setattr(obj,key,getattr(defaults,key))
  for key,allowed in (('morning_triggers',MORNING_TRIGGERS),('evening_triggers',EVENING_TRIGGERS)):
   selected=getattr(obj,key)
   recognized=allowed+LEGACY_EVENING_TRIGGERS if key=='evening_triggers' else allowed
   if not isinstance(selected,list) or any(not isinstance(v,str) or v not in recognized for v in selected):setattr(obj,key,getattr(defaults,key))
   else:
    # Keep the user's valid choices, discard retired login-related evening
    # options and deduplicate. An empty selection remains intentionally empty.
    setattr(obj,key,[k for k in allowed if k in selected])
  return obj
 def save(self,path):
  path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
  fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.settings-',suffix='.json')
  try:
   with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(asdict(self),f,indent=2);f.flush();os.fsync(f.fileno())
   os.replace(tmp,path)
  finally:
   if os.path.exists(tmp):os.unlink(tmp)
 def request(self,event):
  if event not in EVENTS:raise ValueError('Unknown event')
  return dict(event=event,entrance=self.entrance,language=self.language,humour=self.humour,speed=self.speed)
def choose_character(character,previous=None):
 if character!='random':return character if character in CHARACTERS else 'spider'
 import random
 return random.choice([c for c in ('spider','grogu','duo') if c!=previous])
def blocked(settings,busy=False,fullscreen=False):
 if busy:return 'A performance is already running.'
 if settings.dnd:return 'Do not disturb is enabled.'
 if settings.fullscreen and fullscreen:return 'A full-screen application is active.'
 return ''
def popup_position(area,size,root):
 """Place beside visible character bounds; prefer above when side space is tight."""
 import math
 x,y,w,h=area;pw,ph=size;gap=16
 def value(key,default,low=0.,high=1.):
  try:v=float(root.get(key,default))
  except (ValueError,TypeError,AttributeError):v=default
  if not math.isfinite(v):v=default
  return min(high,max(low,v))
 rx=x+w*value('x',.5);ry=y+h*value('y',.65)
 # Radius is the normalized horizontal half-width of the rendered character(s).
 clearance=max(min(110,w*.09),value('radius',0.)*w)+gap
 vertical=max(min(125,h*.14),value('radiusY',0.)*h)+gap
 left=x+gap;right=max(left,x+w-pw-gap);top=y+gap;bottom=max(top,y+h-ph-gap)
 options=[
  (rx+clearance,ry-ph/2,'right'),
  (rx-clearance-pw,ry-ph/2,'left'),
  (rx-pw/2,ry-vertical-ph,'above'),
  (rx-pw/2,ry+vertical,'below')]
 # Prefer the side with room. A wide duo may require placing above both.
 if rx>x+w*.53:options[0],options[1]=options[1],options[0]
 for px,py,side in options:
  if side in ('right','left') and left<=px<=right:return int(px),int(max(top,min(bottom,py)))
  if side in ('above','below') and top<=py<=bottom:return int(max(left,min(right,px))),int(py)
 # Small monitor: choose least displacement from a valid adjacent position.
 def clamp_position(p):return max(left,min(right,p[0])),max(top,min(bottom,p[1]))
 best=min(options,key=lambda p:sum((a-b)**2 for a,b in zip(p,clamp_position(p))))
 px,py=clamp_position(best);return int(px),int(py)

