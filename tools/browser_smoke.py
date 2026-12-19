"""Optional Chromium smoke test; requires Playwright and installed Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
    page=browser.new_page(viewport={'width':1200,'height':820});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'playground/Spider-Man-Lab.html').read_text(encoding='utf-8'));page.wait_for_function('window.__quipmigo !== undefined');page.select_option('#speed','2');page.select_option('#entrance','swing_left');page.click('#play');page.wait_for_function("window.__quipmigo.mode === 'talk'",timeout=12000);assert page.locator('#title').inner_text()=='Water reminder';page.screenshot(path=str(ROOT/'docs/preview.png'));page.click('#done');page.wait_for_function("window.__quipmigo.mode === 'ready'",timeout=12000)
    page.select_option('#event','evening');page.select_option('#entrance','upside_down');page.click('#play');page.wait_for_function("window.__quipmigo.mode === 'talk'",timeout=12000);assert page.locator('#title').inner_text()=='Evening task review';assert page.evaluate('window.__quipmigo.root[2]')>175;page.click('#snooze');page.wait_for_function("window.__quipmigo.mode === 'ready'",timeout=12000)
    page.select_option('#clip','crawl');page.click('#inspect');page.wait_for_function("window.__quipmigo.mode === 'inspect' && !!window.__quipmigo.pose");page.click('#stop');assert page.evaluate('window.__quipmigo.mode')=='ready';assert not errors,errors
    print('PASS: Chromium '+page.evaluate('window.__quipmigo.backend')+', left swing, upside-down descent, headings, Done, Snooze, exit, clip inspect, reset; no JS exceptions.')
    browser.close()
