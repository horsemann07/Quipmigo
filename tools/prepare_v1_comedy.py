"""Turn the 500 supplied jokes into tagged runtime content. No network access."""
from pathlib import Path
import json, unicodedata
ROOT=Path(__file__).resolve().parents[1]
AS=ROOT/'assets/comedy'
CATEGORIES=[('water','water'),('walking','movement'),('stretching','movement'),('morning_greetings','morning'),('pending_tasks','evening'),('procrastination','entertainment'),('deadlines','entertainment'),('corporate_life','entertainment'),('programming','entertainment'),('random_roasts','entertainment')]
HINGLISH={1,6,10,13,15,20,24,27,33,38,42,47,50,52,58,62,65,70,75,80,85,90,94,99,105,110,115,120,125,130,135,140,145,150,152,156,161,165,170,175,180,185,190,195,200,204,208,212,216,220,224,228,232,236,240,244,248,254,258,262,266,270,274,278,285,289,294,298,304,308,312,316,320,324,328,333,336,340,344,348,354,358,363,368,373,383,389,394,399,405,414,420,425,428,434,440,445,450,452,456,460,464,468,472,476,480,484,488,492,495,499}
FRIENDLY={2,5,8,9,13,14,15,18,19,20,21,25,26,29,31,33,38,41,46,51,53,56,57,58,60,63,65,66,67,70,71,72,74,76,77,85,86,88,91,96,97,99,100,101,104,105,106,112,116,118,119,122,124,125,128,131,132,133,135,139,141,142,145,146,149,153,154,155,157,158,161,163,164,166,169,171,172,173,180,182,183,184,185,188,191,193,195,199,204,205,207,210,212,213,214,218,219,222,225,226,230,231,232,233,237,238,242,244,246,249,250,253,254,256,259,261,267,269,270,275,276,281,286,287,289,291,292,293,295,301,302,304,307,311,312,313,315,318,322,323,324,325,329,330,333,334,338,339,342,349,351,352,354,355,356,357,360,365,367,368,371,375,376,378,381,382,383,384,385,387,391,392,395,397,398,400,401,402,403,405,406,410,411,412,413,414,415,416,417,419,420,421,422,424,426,427,429,432,433,435,436,437,438,445,446,448,450,454,455,458,463,464,468,471,474,479,480,482,483,487,493,496}
# Preserve the source unchanged in user_500.txt; these active-wording edits are reviewable.
EDITS={
9:"Coffee can count, but your water bottle is feeling left out.",
10:"Jal hi jeevan hai, par tu toh cactus banne pe tula hai.",
12:"Drink water. It won’t fix your life, but the bottle deserves a chance.",
16:"Iced lattes get all the attention. Your water bottle wants a cameo.",
21:"Drinking water is a better flex than collecting bottles.",
24:"Chai bhi theek hai, par paani ko bhi yaad kar le, legend.",
32:"Hydration reminder: the bottle is still accepting applications.",
35:"Water is free. The motivational lecture costs extra.",
39:"Your bottle is giving neon-yellow warning vibes. Take a sip.",
43:"Your body loves water, and your bottle would like a word.",
45:"One sip for today’s questionable decisions. Go.",
49:"Put down the Coke for a moment and give water a cameo.",
50:"Paani pee le, warna desert ka brand ambassador ban jayega.",
54:"Your imaginary step counter is begging for a plot twist.",
62:"Walk a bit, warna chair tera permanent roommate ban jayega.",
64:"If your Fitbit could talk, it would request a plot twist.",
73:"Desk-to-fridge Olympics. Truly an athlete.",
75:"Thoda walk kar, warna chair bolegi ‘beta, ab bahut hua.’",
82:"Give your chair a day off and take a short walk.",
87:"A short walk beats another round of desk-chair diplomacy.",
90:"Bahar ja, hawa kha. Screen ko bhi break de.",
98:"Two minutes of walking: cheaper than another fancy desk chair.",
107:"Stretch now, or your chair will start charging rent.",
113:"Gently move that neck like you’re checking for the last samosa.",
120:"Kamar ko thoda break de, chair se shaadi nahi hui hai.",
124:"Gently look left, look right, pretend you're crossing a road.",
130:"Seedhe ho jao, Wi-Fi router ke antenna nahi ho.",
134:"Sit comfortably. Your hoodie is doing enough folding for both of you.",
135:"Halka twist maar le, baki zindagi toh ghoom hi rahi hai.",
143:"Try a gentle torso twist; no sound effects required.",
147:"Posture reminder: the chair is not a permanent address.",
148:"Gently tuck your chin before your hoodie starts looking like a turtle shell.",
150:"Kamar ko break de bhai. Stretch gently.",
176:"Morning! The login screen misses you. Apparently someone has to.",
186:"Morning! Your dreams hit snooze, let’s check emails.",
192:"Good morning. The imaginary schedule is already five minutes behind.",
206:"Imagine adding three new tasks just to ignore them.",
215:"The classic meme: 47 tabs open, zero tasks completed.",
216:"Kaam pending aur reels scrolling? Classic office meme.",
223:"Your to-do list looks like a ransom note for your free time.",
241:"Even a fictional to-do list could use an editor.",
245:"Scrolling past the backlog is not clearing it. Classic.",
262:"Kaam chhod ke penguin ki diet research karna: peak procrastination meme.",
267:"Stop waiting for motivation; it left you on read.",
285:"Mouse ghumana bhi Olympic sport hota toh gold pakka.",
309:"Office meme: manager thinks we’re working; Excel is doing the acting.",
320:"Deadline ka pressure? Resume bhi background mein stretch kar raha hai.",
328:"Last-minute submission: Bollywood ka suspense thriller.",
335:"Asking for another extension: confidence level, Bollywood hero.",
341:"Last-minute submissions deserve their own film festival.",
344:"Clock dekh ke saans le, deadline koi horror movie nahi hai.",
363:"Friday ko 4:59 PM pe call aayi? Villain entry music bajao.",
394:"Sick leave ka email bhi Oscars wali script lagta hai.",
403:"Classic developer story: four hours, one missing semicolon.",
409:"Stand-up meme: ChatGPT wrote the code, I provided emotional support.",
428:"Production mein test karna? Villain origin story. Use staging, bhai.",
444:"Hardcoded credentials and ‘security next sprint’: a horror movie.",
447:"Writing unit tests? The plot twist is actually running them.",
449:"Git force push: the villain entrance of teamwork.",
}

def prepare():
    original=(AS/'user_500.txt').read_text(encoding='utf-8').splitlines()
    assert len(original)==500 and len(set(original))==500
    rows=[]; audit=[]
    for i,old in enumerate(original,1):
        category,event=CATEGORIES[(i-1)//50]
        text=EDITS.get(i,old)
        language='hi-Latn' if i in HINGLISH else 'en'
        level='friendly' if i in FRIENDLY else 'savage'
        style='desi' if language=='hi-Latn' else 'tech' if category=='programming' else 'meme' if category in ('corporate_life','procrastination','deadlines') else 'banter' if level=='savage' else 'absurd'
        rows.append(dict(category=category,event=event,language=language,level=level,style=style,text=text,source_number=i))
        if text!=old:audit.append(dict(source_number=i,original=old,active=text))
    for line in (AS/'spider_man_v08_archive.txt').read_text(encoding='utf-8').splitlines():
        if not line or line.startswith('#'):continue
        event,language,level,style,text=line.split('|',4)
        if event in ('done','snooze','dismiss'):
            rows.append(dict(category=event,event=event,language=language,level=level,style=style,text=text.replace(r'\n','\n')))
    assert len(rows)==540 and len({x['text'] for x in rows})==540
    # Preserve every original ID and source number; new entries have their own
    # provenance so old history remains valid.
    def norm(text):
        return ''.join(c for c in unicodedata.normalize('NFKC',text).casefold() if c.isalnum())
    seen={norm(t) for t in original}|{norm(r['text']) for r in rows}
    extra=(AS/'quipmigo_500_dialogues.txt').read_text(encoding='utf-8-sig').splitlines()
    if extra[0]!='category|event|language|level|style|text' or len(extra)!=501:
        raise ValueError('Expected exactly 500 additional dialogue rows')
    categories=dict(CATEGORIES)|{e:e for e in ('done','snooze','dismiss')}
    for i,line in enumerate(extra[1:],1):
        category,event,language,level,style,text=line.split('|',5)
        key=norm(text)
        if categories.get(category)!=event or language not in ('en','hi-Latn') or level not in ('friendly','savage') or style not in ('meme','setup','tech','desi','absurd','banter') or not key or key in seen or '<' in text or len(text)>300:
            raise ValueError(f'Invalid or duplicate new dialogue at row {i}')
        seen.add(key)
        rows.append(dict(category=category,event=event,language=language,level=level,style=style,text=text,extension_number=i))
    assert len(rows)==1040 and len({x['text'] for x in rows})==1040
    (AS/'v1_wording_changes.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (AS/'spider_man.txt').write_text('# category|event|language|level|style|text\n'+'\n'.join('|'.join([r[k] for k in ('category','event','language','level','style')]+[r['text'].replace('\n',r'\n')]) for r in rows)+'\n',encoding='utf-8')
    return rows
if __name__=='__main__':
    r=prepare();print(f'{len(r)} active lines; {len(EDITS)} wording changes')
