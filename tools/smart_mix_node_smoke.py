"""Exercise extracted renderer selection and desktop start bridge in Node.
DOM/animation are stubbed; this is not a browser rendering test.
"""
from pathlib import Path
import json,re,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'assets/desktop_overlay.html';s=p.read_text(encoding='utf-8')
bank,_=json.JSONDecoder().raw_decode(s[s.index('BANK=')+5:])
start=s.index('function joke(e,preferredId)');end=s.index('\nfunction comicGesture',start)
fn=s[start:end]
bridge=next(line.strip() for line in s.splitlines() if line.strip().startswith('start(o){'))
with tempfile.TemporaryDirectory() as tmp:
    for rel in ('assets/desktop_overlay.html','playground/Spider-Man-Cinematic.html','playground/Comedy-Lab.html'):
        html=(ROOT/rel).read_text(encoding='utf-8')
        js='\n'.join(re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',html,re.S))
        path=Path(tmp)/'syntax.js';path.write_text(js,encoding='utf-8')
        subprocess.run(['node','--check',str(path)],check=True)
    code='const BANK='+json.dumps(bank,ensure_ascii=False)+';\n'+"""
const assert=require('node:assert/strict');
let history={},snoozeCounts={},activeJoke=null,event='water';
const widgets={language:{value:'all'},humour:{value:'smart'}};
function $(id){return widgets[id]??(widgets[id]={value:''})}
function persist(){}
"""+fn+'\n'+"""
let checked=0;
for(const e of ['water','movement','morning','evening','entertainment','done','snooze','dismiss'])
 for(const l of ['all','en','hi-Latn']){
  history={};snoozeCounts={water:3};$('language').value=l;$('humour').value='smart';
  const pool=BANK.filter(r=>r.character==='spider_man'&&r.event===e&&(l==='all'||l===r.language));
  const seen=[];for(let i=0;i<pool.length;i++){joke(e);seen.push(activeJoke.id);}
  assert.equal(new Set(seen).size,pool.length);
  assert.deepEqual(new Set(seen),new Set(pool.map(r=>r.id)));
  joke(e);assert.equal(activeJoke.id,seen[0]);checked++;
 }
let mode='ready',titles={water:'Water'},DATA={scenes:{swing_left:[]}},desktopRAF=0;
function play(id){event=$('event').value;joke(event,id);}
function requestAnimationFrame(){return 1;}function frame(){}
const dexDesktop={"""+bridge+"""};
let row=BANK.find(r=>r.character==='spider_man'&&r.event==='water'&&r.extension_number);
assert.ok(dexDesktop.start({event:'water',entrance:'swing_left',language:row.language,humour:'smart',speed:'2',joke_id:row.id}));
assert.equal(activeJoke.id,row.id);
console.log('PASS: '+checked+' complete Smart Mix JS pools, LRU cycle, preferred ID bridge; all three scripts parse.');
"""
    path=Path(tmp)/'smoke.js';path.write_text(code,encoding='utf-8')
    subprocess.run(['node',str(path)],check=True)
