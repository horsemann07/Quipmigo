"""Refresh the offline comedy lab with all user categories and response pools."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'playground/Comedy-Lab.html'
s=p.read_text(encoding='utf-8').replace('V0.8.0','V1.0.0').replace('Test punchlines without waiting for animations.', '500 supplied jokes + 40 response lines. Test punchlines without waiting for animations.')
rows=[r for r in json.loads((ROOT/'assets/dialogue_bank.json').read_text(encoding='utf-8')) if r['character']=='spider_man']
a=s.index('const rows=')+len('const rows=');_,n=json.JSONDecoder().raw_decode(s[a:]);s=s[:a]+json.dumps(rows,ensure_ascii=False).replace('</','<\\/')+s[a+n:]
a=s.index('const names=');b=s.index('let bag=',a)
s=s[:a]+'''const names={all:'All categories',water:'Water reminder',walking:'Walking',stretching:'Stretching',morning_greetings:'Morning greetings',pending_tasks:'Pending tasks',procrastination:'Procrastination',deadlines:'Deadlines',corporate_life:'Corporate life',programming:'Programming',random_roasts:'Random roasts',done:'Done reaction',snooze:'Snooze reaction',dismiss:'Dismiss reaction'};for(let [k,v] of Object.entries(names))$('category').add(new Option(v,k));$('category').value='all';'''+s[b:]
s=s.replace("r.event===$('category').value", "($('category').value==='all'||r.category===$('category').value)").replace("active=bag.pop();last=active.id;", "active=bag.pop();if(!active){$('event').textContent='NO MATCH';$('joke').textContent='Try another filter.';$('style').textContent='';$('info').textContent='0 matches';return}last=active.id;").replace('names[active.event]','names[active.category]').replace("function rate(value){ratings[active.id]", "function rate(value){if(!active)return;ratings[active.id]")
p.write_text(s,encoding='utf-8')
