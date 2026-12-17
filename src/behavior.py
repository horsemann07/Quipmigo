"""Task 01 selection core. Dependency-free, local only. No Windows scheduler here."""
from collections import deque
from pathlib import Path
import json, random
ROOT=Path(__file__).resolve().parents[1]
TITLES={'water':'Water reminder','morning':'Morning task planning','evening':'Evening task review','entertainment':'Just for fun','snooze':'Reminder snoozed','done':'Nice work'}
DIALOGUES=json.loads((ROOT/'assets/dialogues.json').read_text(encoding='utf-8'))
RIG=json.loads((ROOT/'assets/rig.json').read_text(encoding='utf-8'))
class Selector:
    def __init__(self,seed=None):
        self.rng=random.Random(seed);self.bags={};self.last={};self.scene_last=None
    def pick(self,key,items):
        if not items:raise ValueError('Empty compatible pool')
        bag=self.bags.get(key,[])
        if not bag:
            bag=list(items);self.rng.shuffle(bag)
            if len(bag)>1 and bag[-1]==self.last.get(key):bag[-1],bag[0]=bag[0],bag[-1]
            self.bags[key]=bag
        result=bag.pop();self.last[key]=result;return result
    def dialogue(self,character,event):
        return self.pick(('dialogue',character,event),DIALOGUES[character][event])
    def performance(self,event='water',character='spider_man'):
        if event not in ('water','morning','evening','entertainment'):raise ValueError('Unsupported event')
        if character!='spider_man':raise ValueError('Only Spider-Man proxy renderer available; other assets pending')
        return {'character':character,'event':event,'title':TITLES[event], 'entrance':self.pick('entrance',list(RIG['scenes'])), 'line':self.dialogue(character,event)}
