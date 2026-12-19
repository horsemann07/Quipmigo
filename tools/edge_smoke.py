from pathlib import Path
from playwright.sync_api import sync_playwright
import math,os
R=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
 page=b.new_page(viewport={'width':1200,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((R/'playground/Spider-Man-Cinematic.html').read_text(encoding='utf-8'));page.wait_for_function('window.__quipmigo !== undefined',timeout=30000)
 print('Backend:',page.evaluate('window.__quipmigo.backend'),flush=True)
 for width in [1200,760,1700]:
  page.set_viewport_size({'width':width,'height':1000})
  if width==1700: page.locator('#stage').evaluate("e=>{e.style.minHeight='0';e.style.height='290px';e.style.aspectRatio='auto'}")
  for name,side in [('wall_left',-1),('wall_right',1)]:
   out=page.evaluate('''n=>{let d=window.__quipmigo,m=d.metrics(n),rows=[];for(let i=0;i<=180;i++){let t=d.duration(n)*i/180,q=d.sample(n,t);rows.push({t,root:q.root,phase:q.phase,targets:d.wallContacts(n,t),finite:q.pose.flat().every(Number.isFinite),floor:d.contact(n,t)})}let r=document.querySelector('#canvas').getBoundingClientRect();return {m,rows,expected:Math.max(5.3,3.15*r.width/r.height)}}''',name)
   m=out['m'];rows=out['rows'];assert abs(m['edge']-side*out['expected'])<.025,(name,m,out['expected']);assert all(r['finite'] and all(math.isfinite(x) for x in r['root']) for r in rows)
   climb=[r for r in rows if r['phase'].startswith('EDGE CRAWL')];assert len(climb)>40
   err=max(math.dist(x['goal'],x['actual']) for r in climb for x in r['targets'] if x['planted']);print(width,name,'edge',round(m['edge'],3),'planted target max error',round(err,5),'flight',round(m['flight'],3),flush=True)
   assert err<.035,(name,err)
   assert all(abs(r['root'][0]-(m['edge']-side*.55))<1e-7 for r in climb)
   assert rows[-1]['floor']<1e-6 and abs(rows[-1]['root'][0])<1
   assert any(r['phase'].startswith('WALL JUMP') for r in rows)
   assert max(r['root'][1] for r in rows if r['phase'].startswith('WALL JUMP'))>climb[-1]['root'][1]+.1
  assert not errors,errors
 page.set_viewport_size({'width':1200,'height':1000});page.locator('#stage').evaluate("e=>{e.style.minHeight='';e.style.height='';e.style.aspectRatio=''}")
 for name in ['wall_left','wall_right']:
  page.select_option('#entrance',name);page.locator('#scrub').evaluate('(e)=>{e.value=420;e.dispatchEvent(new Event("input"))}');page.screenshot(path=str(R/f'docs/{name}-edge.png'))
  page.locator('#scrub').evaluate('(e)=>{e.value=790;e.dispatchEvent(new Event("input"))}');page.screenshot(path=str(R/f'docs/{name}-jump.png'))
  page.select_option('#speed','2');page.click('#play');page.wait_for_function("window.__quipmigo.mode === 'talk'",timeout=35000);assert page.locator('#title').inner_text()=='Water reminder';page.click('#done' if name=='wall_left' else '#snooze');page.wait_for_function("window.__quipmigo.mode === 'ready'",timeout=35000)
 assert not errors,errors;print('PASS: both wall entrances, responsive edges, IK target accuracy, inward jump, reminder, reaction and exit; no JavaScript errors.');b.close()
