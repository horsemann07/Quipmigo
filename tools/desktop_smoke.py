"""Browser-level test of actual desktop renderer. Does NOT validate Windows compositing."""
import os,io,time
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def wait(page,expression,timeout=45000):
 end=time.monotonic()+timeout/1000
 while time.monotonic()<end:
  if page.evaluate(expression):return
  page.wait_for_timeout(100)
 raise AssertionError('Timed out: '+expression)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-gpu'])
 page=b.new_page(viewport={'width':1000,'height':600});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((ROOT/'assets/desktop_overlay.html').read_text(encoding='utf-8'));wait(page,'window.dexDesktop !== undefined',timeout=30000)
 print('Backend:',page.evaluate('dexDesktop.snapshot().backend'),flush=True)
 idle=Image.open(io.BytesIO(page.screenshot(omit_background=True))).convert('RGBA');assert idle.getchannel('A').getextrema()==(0,0),idle.getchannel('A').getextrema()
 assert not page.evaluate('dexDesktop.snapshot().raf');assert page.evaluate('document.querySelector("#canvas").getBoundingClientRect().width')==1000
 skills=page.evaluate('dexDesktop.snapshot().skills');assert len(skills)==13
 for name in skills:
  assert page.evaluate('n=>{let d=window.__quipmigo;for(let i=0;i<=50;i++){let q=d.sample(n,d.duration(n)*i/50);if(!q.root.every(Number.isFinite)||!q.pose.flat().every(Number.isFinite))return false}return true}',name),name
 print('All 13 paths numerically sampled. Idle frame completely transparent.',flush=True)
 def start(name,event):
  assert page.evaluate('o=>dexDesktop.start(o)',dict(event=event,entrance=name,language='all',humour='all',speed='2'))
  assert not page.evaluate('o=>dexDesktop.start(o)',dict(event=event,entrance=name,language='all',humour='all',speed='2'))
 for name,event,action in [('wall_left','water','done'),('wall_right','morning','snooze'),('upside_down','evening','dismiss'),('swing_left','entertainment','done')]:
  start(name,event);wait(page,'dexDesktop.snapshot().mode === "talk"',timeout=45000);s=page.evaluate('dexDesktop.snapshot()');assert s['line'] and s['dialog'] and s['event']==event
  img=Image.open(io.BytesIO(page.screenshot(omit_background=True))).convert('RGBA');assert img.getchannel('A').getextrema()==(0,255);assert img.getpixel((0,0))[3]==0
  if name=='wall_left':img.save(ROOT/'docs/desktop-transparent-frame.png')
  assert page.evaluate('a=>dexDesktop.respond(a)',action);wait(page,'dexDesktop.snapshot().mode === "ready"',timeout=45000);assert not page.evaluate('dexDesktop.snapshot().raf');assert Image.open(io.BytesIO(page.screenshot(omit_background=True))).convert('RGBA').getchannel('A').getextrema()==(0,0)
  print(name,event,action,'PASS',flush=True)
 start('swing_right','water');assert page.evaluate('dexDesktop.stop()');assert not page.evaluate('dexDesktop.snapshot().raf');assert not errors,errors
 print('PASS: all 13 sampled, four complete performances, alpha, event bridge, busy rejection, stop, idle rendering. No JS errors.');b.close()
