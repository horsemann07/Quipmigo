"""Build the authored Spider-Man comedy bank and patch active renderer assets.
Run from any directory. Idempotent. Motion/geometry are deliberately untouched.
"""
import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AS=ROOT/'assets'; SOURCE=AS/'comedy/spider_man.txt'
def authored():
    from prepare_v1_comedy import prepare
    rows=prepare()
    for row in rows:
        row['id']='v1-'+hashlib.sha256((row['event']+'|'+row['text']).encode()).hexdigest()[:16]
        row['character']='spider_man'
    assert len(rows)==len({r['text'] for r in rows})
    return rows
JS=r'''let history={},snoozeCounts={},activeJoke=null;const histKey='quipmigo.comedy.history.v3';function readHistory(){try{let h=JSON.parse(localStorage.getItem(histKey)||'{}');if(h&&typeof h==='object'&&!Array.isArray(h))history=h;return true}catch{return false}}let persistent=readHistory();function persist(){try{localStorage.setItem(histKey,JSON.stringify(history));persistent=true}catch{persistent=false}$('history-status').textContent=persistent?'Comedy history saved locally':'Session history (browser storage unavailable)'}persist();$('clear-history').onclick=()=>{history={};snoozeCounts={};persist()};
function joke(e,preferredId){let lang=$('language').value,level=$('humour').value,rows=BANK.filter(x=>x.character==='spider_man'&&x.event===e);let pool=rows.filter(x=>(lang==='all'||x.language===lang)&&(['all','smart'].includes(level)||x.level===level));let preferred=typeof preferredId==='string'?pool.find(x=>x.id===preferredId):null;if(preferred){activeJoke=preferred;return preferred.text}let count=snoozeCounts[event]||0;if(e==='snooze'&&count>=2&&['all','savage'].includes(level))pool=pool.filter(x=>x.level==='savage');if(!pool.length)throw new Error('No matching comedy pool: '+e);let k='spider_man:'+e,seen=Array.isArray(history[k])?history[k]:[],positions=new Map(seen.map((id,i)=>[id,i])),available=pool.filter(x=>!positions.has(x.id));if(available.length&&level==='smart'){let lookup=new Map(rows.map(x=>[x.id,x])),recent=seen.slice(-6).map(id=>lookup.get(id)).filter(Boolean),score=x=>recent.reduce((sum,r,i)=>sum+(i+1)*['style','level','language'].filter(key=>x[key]===r[key]).length,0),best=Math.min(...available.map(score));available=available.filter(x=>score(x)===best)}let x=available.length?available[Math.floor(Math.random()*available.length)]:pool.reduce((a,b)=>positions.get(a.id)<positions.get(b.id)?a:b);history[k]=[...seen.filter(id=>id!==x.id),x.id].slice(-1024);persist();activeJoke=x;return x.text}
function comicGesture(){let style=activeJoke?.style||'banter',beat=Math.floor(clock/2.4)%3;let clips={meme:['point','shrug','idle'],setup:['wave','point','idle'],tech:['point','shrug','idle'],desi:['shrug','point','idle'],absurd:['shrug','laugh','idle'],banter:['wave','shrug','idle']};return (clips[style]||clips.banter)[beat]}
'''
RESPOND=r'''function respond(which,preferredId){if(mode!=='talk')return;action=which;if(which==='snooze')snoozeCounts[event]=(snoozeCounts[event]||0)+1;else snoozeCounts[event]=0;let line=joke(which,preferredId),style=activeJoke?.style;reactionClip=which==='done'?(style==='meme'?'shrug':pick('doneclip',['celebrate','clap','thumbs_up','laugh'])):which==='snooze'?(style==='tech'?'slow_clap':style==='meme'?'shrug':'facepalm'):'wave';reactDuration=Math.max(DATA.clips[reactionClip].at(-1)[0]+.7,Math.min(8,1.1+line.length/20));prevPose=current?.pose;show(line,which==='dismiss'?'See you':titles[which],false);state('reaction','Playing '+reactionClip+' reaction')}
'''
def patch(path,bank):
    s=path.read_text(encoding='utf-8'); start=s.index('BANK=')+5; _,length=json.JSONDecoder().raw_decode(s[start:]);s=s[:start]+json.dumps(bank,ensure_ascii=False,separators=(',',':'))+s[start+length:]
    s=re.sub(r'BANK\.push\(\.\.\.\[.*?\]\);','',s,count=1)
    if "movement:'Movement break reminder'" not in s:s=s.replace('const titles={water:',"const titles={movement:'Movement break reminder',water:",1)
    if '<option value="movement">' not in s:s=s.replace('<option value="entertainment">','<option value="movement">Movement break reminder</option><option value="entertainment">',1)
    s=s.replace("['water','morning','evening','entertainment'].includes(o.event)","['water','morning','evening','movement','entertainment'].includes(o.event)")
    a=s.index('let history={},'); b=s.index("let mode='ready'",a);s=s[:a]+JS+s[b:]
    a=s.index('function respond(which');b=s.index('function legacySequence',a);s=s[:a]+RESPOND+s[b:]
    s=s.replace("clip=upside?'hang_wave':clock%6<1.5?'wave':clock%6<3?'point':'idle'","clip=upside?'hang_wave':comicGesture()")
    if 'id="comedy-css"' not in s:s=s.replace('</head>','<style id="comedy-css">#line{white-space:pre-line}</style></head>',1)
    if path.name=='desktop_overlay.html':
        s=s.replace('function play(){','function play(preferredId){').replace('displayLine=joke(event);','displayLine=joke(event,preferredId);').replace('play();if(!desktopRAF)','play(o.joke_id);if(!desktopRAF)').replace("respond(a){if(mode!=='talk'","respond(a,preferredId){if(mode!=='talk'").replace('respond(a);return true},','respond(a,preferredId);return true},')
    s=s.replace('<select id="humour"><option value="all">Mixed', '<select id="humour"><option value="smart">All / Smart Mix</option><option value="all">Mixed')
    s=s.replace("['all','friendly','savage'].includes(o.humour)","['smart','all','friendly','savage'].includes(o.humour)")
    path.write_bytes(s.encode('utf-8'))
def main():
    rows=authored();p=AS/'dialogue_bank.json';old=json.loads(p.read_text(encoding='utf-8'));bank=[x for x in old if x['character']!='spider_man']+rows
    p.write_text(json.dumps(bank,ensure_ascii=False,indent=2),encoding='utf-8')
    (AS/'movement_dialogues.json').write_text(json.dumps([x for x in rows if x['event']=='movement'],ensure_ascii=False,indent=2),encoding='utf-8')
    # Keep historical assets for old prototype but remove stale lines from active cinematic/desktop runtime.
    for path in [ROOT/'playground/Spider-Man-Cinematic.html',AS/'desktop_overlay.html']:patch(path,bank)
    print(f'{len(rows)} authored Spider-Man lines, {len(bank)} total including inactive future characters')
if __name__=='__main__':main()
