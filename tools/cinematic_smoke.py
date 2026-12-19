from pathlib import Path
from playwright.sync_api import sync_playwright
import os,math,json
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
    page=b.new_page(viewport={'width':1200,'height':1000}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'playground/Spider-Man-Cinematic.html').read_text(encoding='utf-8'));page.wait_for_function('window.__quipmigo !== undefined',timeout=30000)
    print('Backend:',page.evaluate('window.__quipmigo.backend'),flush=True)
    out=page.evaluate('''()=>{let d=window.__quipmigo,all={};for(let n of ['swing_left','swing_right','upside_down','hero_drop','wall_left','wall_right','web_zip','slingshot','backflip','peek','ceiling','run_slide','acrobatics']){let dur=d.duration(n),rows=[];for(let i=0;i<=100;i++){let t=dur*i/100,q=d.sample(n,t);rows.push({t,root:q.root,phase:q.phase,rope:d.rope(n,t),length:q.length??null,contact:d.contact(n,t),finite:q.pose.flat().every(Number.isFinite)})}all[n]={dur,rows,metrics:d.metrics(n)}}return all}''')
    for n,o in out.items():
        rows=o['rows'];assert all(x['finite'] and all(math.isfinite(y) for y in x['root']) for x in rows),n
        print(n,round(o['dur'],2), 'x range',round(min(x['root'][0] for x in rows),2),round(max(x['root'][0] for x in rows),2),'final contact',round(rows[-1]['contact'],3),flush=True)
        if n.startswith('swing'):
            active=[r for r in rows if r['phase'].startswith('SWING')];assert len(active)>5;err=max(abs(r['rope']-r['length']) for r in active);assert err<1e-7,(n,err);print('fixed length max error',err,'metrics',o['metrics'],flush=True)
            assert abs(rows[-1]['contact'])<1e-7
    assert not errors,errors
    for name,frac,file in [('swing_left',.38,'swing'),('upside_down',.85,'descent'),('hero_drop',.69,'landing')]:
        page.select_option('#entrance',name);page.locator('#scrub').evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("input"))}',int(frac*1000));page.screenshot(path=str(ROOT/f'docs/cinematic-{file}.png'))
    page.select_option('#speed','2');page.select_option('#entrance','swing_left');page.click('#play');page.wait_for_function("window.__quipmigo.mode === 'talk'",timeout=35000);assert page.locator('#title').inner_text()=='Water reminder';page.click('#done');page.wait_for_function("window.__quipmigo.mode === 'ready'",timeout=35000)
    page.select_option('#entrance','upside_down');page.select_option('#event','evening');page.click('#play');page.wait_for_function("window.__quipmigo.mode === 'talk'",timeout=35000);assert page.locator('#title').inner_text()=='Evening task review';page.click('#snooze');page.wait_for_function("window.__quipmigo.mode === 'ready'",timeout=35000)
    assert not errors,errors;print('PASS: all 13 entrance plans sampled; fixed rope lengths; actual playback, reminder labels, Done/Snooze and exits; no JS exceptions.',flush=True);b.close()
