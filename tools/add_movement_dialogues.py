"""Extend only the desktop renderer; keep all approved animation code unchanged."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
rows=[]
lines={('en','friendly'):["Even superheroes need a stretch. Stand up and take a short walk.","My spider-sense says it is time to unstick yourself from that chair.","Let's give your legs a cameo in today's episode.","Time for a walk. No skyscrapers required.","The chair can handle a few minutes without you."],('en','savage'):["You and that chair have been in a committed relationship for an hour.","I climb walls. You can at least climb out of your chair.","Your legs are not deprecated APIs. Use them.","Your office chair has officially become your sidekick. Give it a break.","Even my web has more movement than your current workstation routine."],('hi-Latn','friendly'):["Bhai, thoda walk kar le. Chair ko bhi break chahiye.","Spider-sense bol raha hai, ek chhota sa stretch ho jaye.","Chal, do minute pairon ko bhi screen time de.","Thoda chal phir kaam karna, boss.","Ek walk le le. Web swing optional hai."],('hi-Latn','savage'):["Bhai, chair ke saath itni loyalty? Thoda walk bhi kar le.","Pair koi legacy feature nahi hain. Use kar le.","Main deewar chadh leta hoon, tu chair se uth ja bas.","Chair ne overtime approve nahi kiya. Break le.","Laptop charging pe hai, tu chair pe permanently docked kyun hai?"]}
for (lang,level),texts in lines.items():
 for text in texts:rows.append(dict(id=f'spider_man-movement-{len(rows)+1:02}',character='spider_man',event='movement',language=lang,level=level,text=text))
p=ROOT/'assets/movement_dialogues.json';p.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
p=ROOT/'assets/desktop_overlay.html';s=p.read_text(encoding='utf-8')
# The desktop HTML embeds BANK via a JS declaration; add entries without touching any motion code.
if "movement:'Movement break reminder'" not in s:
 s=s.replace("const titles={water:","const titles={movement:'Movement break reminder',water:",1)
 s=s.replace('<option value="entertainment">Just for fun</option>','<option value="movement">Movement break reminder</option><option value="entertainment">Just for fun</option>',1)
 s=s.replace("['water','morning','evening','entertainment'].includes(o.event)","['water','morning','evening','movement','entertainment'].includes(o.event)",1)
 s=s.replace('const titles={', 'BANK.push(...'+json.dumps(rows,ensure_ascii=False,separators=(',',':'))+');const titles={',1)
p.write_text(s,encoding='utf-8')
