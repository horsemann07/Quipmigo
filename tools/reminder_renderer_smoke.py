"""Validate movement reminder on the actual local renderer, not Windows compositing."""
import os,time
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
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-gpu'])
    page=b.new_page(viewport={'width':900,'height':540});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'assets/desktop_overlay.html').read_text(encoding='utf-8'));wait(page,'window.dexDesktop !== undefined',timeout=30000)
    assert len(page.evaluate('dexDesktop.snapshot().skills'))==13
    payload=dict(event='movement',entrance='peek',language='hi-Latn',humour='savage',speed='2')
    assert page.evaluate('o=>dexDesktop.start(o)',payload)
    wait(page,'dexDesktop.snapshot().mode === "talk"',timeout=45000)
    s=page.evaluate('dexDesktop.snapshot()');assert s['title']=='Movement break reminder' and s['event']=='movement' and s['line']
    import json
    lines=json.loads((ROOT/'assets/movement_dialogues.json').read_text(encoding='utf-8'));assert s['line'] in [r['text'] for r in lines if r['language']=='hi-Latn' and r['level']=='savage']
    print('PASS:',s['backend'],s['title'],s['line'],flush=True)
    assert page.evaluate('dexDesktop.respond("snooze")');wait(page,'dexDesktop.snapshot().mode === "ready"',timeout=45000)
    assert not page.evaluate('dexDesktop.snapshot().raf');assert not errors,errors
    print('PASS: movement snooze reaction, exit, idle loop stopped; 13 skills retained; no JS errors.')
    b.close()
