"""Rotation for the expanded story animations."""
import json, random, os, tempfile
from pathlib import Path

SCENES = {
 'W01': dict(id='W01', group='water', label='Glass theft', gag='steal', story='Jerry steals the glass and escapes.'),
 'W02': dict(id='W02', group='water', label='Balloon ambush', gag='splash', story='Jerry drops a balloon on Tom.'),
 'M01': dict(id='M01', group='movement', label='Chase and skid', gag='chase', story='Tom chases Jerry and misses.'),
 'AM01': dict(id='AM01', group='morning', label='Alarm clock prank', gag='spook', story='Jerry wakes Tom with an alarm.'),
 'PM06': dict(id='PM06', group='evening', label='One-night truce', gag='truce', story='Jerry shares a pillow with Tom.'),
 'W03': dict(id='W03', group='water', label='Leaky bottle revenge', gag='splash', story='Jerry removes the cap and Tom gets sprayed.'),
 'W04': dict(id='W04', group='water', label='The invisible sip', gag='steal', story='Jerry secretly drinks through a long straw.'),
 'W05': dict(id='W05', group='water', label='Ice cube slip', gag='chase', story='Tom slides on a loose ice cube.'),
 'W06': dict(id='W06', group='water', label='Two cups, one truce', gag='truce', story='Both share a water break.'),
 'M02': dict(id='M02', group='movement', label='Jump-rope tangle', gag='tangle', story='Tom mistimes a jump and tangles his feet.'),
 'T01': dict(id='T01', group='deadline', label='The deadline avalanche', gag='spook', story='The papers collapse after Jerry adds another file.'),
 'C01': dict(id='C01', group='celebration', label='Victory high five', gag='truce', story='Tom and Jerry celebrate a completed task.'),
}
GROUPS = {g: [k for k,v in SCENES.items() if v['group']==g] for g in ('water','movement','morning','evening','deadline','celebration')}
DUO_SKILLS = {'auto':'Automatic — rotate by reminder', **{k:v['label'] for k,v in SCENES.items()}}

class DuoRotation:
    def __init__(self,path):
        self.path=Path(path)
        self.history={}
        try:
            if self.path.stat().st_size<65536:
                obj=json.loads(self.path.read_text(encoding='utf-8'))
                if isinstance(obj,dict):
                    for group,ids in obj.items():
                        if group in GROUPS and isinstance(ids,list):
                            self.history[group]=list(dict.fromkeys(x for x in ids if isinstance(x,str) and x in SCENES and x in GROUPS[group]))
        except (OSError,ValueError): pass

    def pick(self,group):
        if group=='entertainment':group=random.choice(('water','movement','morning','evening'))
        pool=GROUPS.get(group,GROUPS['water'])
        seen=self.history.get(group,[])
        unused=[k for k in pool if k not in seen]
        key=random.choice(unused) if unused else seen[0]
        self.history[group]=[k for k in seen if k!=key]+[key]
        name=None
        try:
            self.path.parent.mkdir(parents=True,exist_ok=True)
            with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=self.path.parent,delete=False) as f:
                name=f.name;json.dump(self.history,f)
            os.replace(name,self.path)
        except OSError:pass
        finally:
            if name and os.path.exists(name):
                try:os.unlink(name)
                except OSError:pass
        return key

def dialogue(event,text,language,scene_id=None):
    """Retain the existing filtered joke as the punchline."""
    en={'water':'Jerry! That is MY water!','movement':'Stop running, Jerry!','morning':'Jerry, no trouble today!','evening':'A truce until tomorrow?','deadline':'Jerry! Not more paperwork!','celebration':'Truce! We did it!','entertainment':'Just you wait, Jerry!'}
    hi={'water':'Jerry! Mera paani wapas de!','movement':'Jerry, ruk zara!','morning':'Aaj koi shararat nahi, Jerry!','evening':'Kal tak dosti, Jerry?','deadline':'Jerry! Aur paperwork nahi!','celebration':'Ho gaya, boss!','entertainment':'Kuch gyaan de?'}
    # The existing language checklist can produce a list on some versions.
    hinglish=language=='hi-Latn' or language==['hi-Latn']
    scene=SCENES.get(scene_id,{})
    event=scene.get('group',event) if event not in ('deadline','celebration') else event
    if scene.get('gag')=='truce':
        openings={'water':('Water break. Truce, Jerry?','Paani break. Dosti, Jerry?'),'movement':('One stretch, no tricks.','Ek stretch, koi shararat nahi.'),'morning':('Let’s get the plan done.','Chalo, aaj ka plan banayein.'),'evening':('We both need a break.','Dono ko break chahiye.'),'celebration':('Truce! We did it!','Dosti! Ho gaya, boss!')}
        opening=openings.get(event,('Truce for now.','Abhi ke liye dosti.'))[int(hinglish)]
    else:
        openings={'W03':('Jerry, you loosened the cap!','Jerry! Dhakkan kisne khola?'),'W04':('Where did all my water go?','Mera paani kahan gaya?'),'W05':('Who put ice on the floor?','Floor pe baraf kisne rakhi?'),'M02':('That rope is cheating!','Yeh rassi cheating kar rahi hai!'),'T01':('Not another file!','Ek aur file? Bas kar!')}
        opening=openings[scene_id][int(hinglish)] if scene_id in openings else (hi if hinglish else en).get(event,'Ready?')
    return 'Tom: '+opening+'\nJerry: '+text
