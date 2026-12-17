"""Check the actual embedded JavaScript comedy selection and desktop bridge."""
import os,json,time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def wait(page,expression,timeout=45000):
 end=time.monotonic()+timeout/1000
 while time.monotonic()<end:
  if page.evaluate(expression):return
  page.wait_for_timeout(100)
 raise AssertionError('Timed out: '+expression)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-gpu']);page=b.new_page(viewport={'width':900,'height':540});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((ROOT/'assets/desktop_overlay.html').read_text(encoding='utf-8'));wait(page,'window.dexDesktop !== undefined',timeout=30000)
 assert len(page.evaluate('dexDesktop.snapshot().skills'))==13
 result=page.evaluate('''()=>{let n=0;for(let e of ['water','movement','morning','evening','entertainment','done','snooze','dismiss'])for(let l of ['en','hi-Latn'])for(let h of ['friendly','savage']){history={};$('language').value=l;$('humour').value=h;let pool=BANK.filter(r=>r.character==='spider_man'&&r.event===e&&r.language===l&&r.level===h),seen=[];for(let i=0;i<pool.length;i++)seen.push(joke(e));if(new Set(seen).size!==pool.length||seen.some(t=>!pool.some(r=>r.text===t))||joke(e)===seen.at(-1))throw Error('Pool error '+e+' '+l+' '+h);n++}return n}''')
 print(f'PASS: {result} actual JS filter pools, no duplicates within cycle or immediate repeat across cycle',flush=True)
 assert page.evaluate('''()=>{history={};$('language').value='en';$('humour').value='all';event='water';snoozeCounts={water:2,morning:0};for(let i=0;i<12;i++){joke('snooze');if(activeJoke.level!=='savage')return false}return true}''')
 print('PASS: per-event snooze escalation selects savage lines',flush=True)
 assert page.evaluate("""()=>{history={};$('language').value='all';$('humour').value='all';let seen=[];for(let i=0;i<250;i++)seen.push(joke('entertainment'));return new Set(seen).size===250&&joke('entertainment')!==seen.at(-1)}""")
 print('PASS: 250-line mixed pool, no repeat in full cycle',flush=True)
 payload=dict(event='entertainment',entrance='upside_down',language='hi-Latn',humour='friendly',speed='2')
 assert page.evaluate('o=>dexDesktop.start(o)',payload);wait(page,'dexDesktop.snapshot().mode === "talk"',timeout=45000)
 s=page.evaluate('dexDesktop.snapshot()');assert s['title']=='Just for fun' and s['line'];print('PASS: entertainment performance:',s['line'].replace('\n',' / '),flush=True)
 assert page.evaluate('dexDesktop.respond("dismiss")');wait(page,'dexDesktop.snapshot().mode === "reaction"',timeout=10000);r=page.evaluate('dexDesktop.snapshot()');assert r['title']=='See you' and r['line']!='See you around.';print('PASS: randomized dismiss line:',r['line'].replace('\n',' / '),flush=True)
 wait(page,'dexDesktop.snapshot().mode === "ready"',timeout=45000);assert not page.evaluate('dexDesktop.snapshot().raf');assert not errors,errors
 print('PASS: exit and idle render stop; no page errors',flush=True);b.close()
