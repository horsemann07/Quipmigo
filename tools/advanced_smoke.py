from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
    page=b.new_page(viewport={'width':1200,'height':900}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    html=(ROOT/'playground/Spider-Man-Advanced.html').read_text(encoding='utf-8');page.route('http://quipmigo.test/**',lambda route:route.fulfill(status=200,content_type='text/html',body=html))
    page.set_content(html);page.wait_for_function('window.__quipmigo !== undefined',timeout=30000);print('backend',page.evaluate('window.__quipmigo.backend'),flush=True);assert page.evaluate('window.__quipmigo.jointCount')==37
    page.select_option('#speed','2');page.select_option('#entrance','swing_left');page.click('#play');page.wait_for_function("window.__quipmigo.mode === 'talk'",timeout=30000);assert page.locator('#title').inner_text()=='Water reminder';page.screenshot(path=str(ROOT/'docs/advanced-preview.png'));page.click('#done');page.wait_for_function("window.__quipmigo.mode === 'ready'",timeout=30000)
    page.select_option('#entrance','upside_down');page.select_option('#event','evening');page.select_option('#language','hi-Latn');page.select_option('#humour','savage');page.click('#play');page.wait_for_function("window.__quipmigo.mode === 'talk'",timeout=30000);assert page.locator('#title').inner_text()=='Evening task review';assert 'Bhai' in page.locator('#line').inner_text();page.click('#snooze');page.wait_for_function("window.__quipmigo.mode === 'ready'",timeout=30000)
    h=page.evaluate('window.__quipmigo.history');assert h;print('Browser localStorage available:',page.evaluate('window.__quipmigo.persistent'),flush=True)
    page.select_option('#entrance','slingshot');page.click('#play');page.wait_for_function('!!window.__quipmigo.anchor2',timeout=30000);page.click('#stop');assert page.evaluate('window.__quipmigo.mode')=='ready';page.click('#clear-history');assert page.evaluate('window.__quipmigo.history')=={};assert not errors,errors
    print('PASS: advanced preview, skinned rig, left swing, inverted descent, labels, language/humour, responses, two anchors, history and reset; no JS exceptions.',flush=True);b.close()
