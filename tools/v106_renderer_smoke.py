"""Optional local browser test of the desktop-selected dialogue ID bridge.
Requires Playwright and an installed Chromium. No Windows verification.
"""
import os
import sys
import time
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from playwright.sync_api import sync_playwright
from desktop.comedy import DesktopComedy
from desktop.core import ROOT

def wait(page, mode):
    page.wait_for_function('mode => dexDesktop.snapshot().mode === mode', arg=mode, timeout=45000)

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
    selector=DesktopComedy(ROOT/'assets/desktop_overlay.html',Path(tmp)/'history.json',seed=11)
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-gpu'])
    page=browser.new_page(viewport={'width':900,'height':540})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'assets/desktop_overlay.html').read_text(encoding='utf-8'))
    page.wait_for_function('typeof window.dexDesktop === "object"',timeout=30000)
    assert len(page.evaluate('dexDesktop.snapshot().skills'))==13
    for event,language,humour in [('water','all','all'),('movement','hi-Latn','savage')]:
        row=selector.pick(event,language,humour)
        payload=dict(event=event,entrance='peek',language=language,humour=humour,speed='2',joke_id=row['id'])
        assert page.evaluate('o=>dexDesktop.start(o)',payload)
        wait(page,'talk')
        assert page.evaluate('dexDesktop.snapshot().line')==row['text']
        reaction=selector.pick('done',language,humour,source_event=event)
        assert page.evaluate('id=>dexDesktop.respond("done",id)',reaction['id'])
        assert page.evaluate('dexDesktop.snapshot().line')==reaction['text']
        wait(page,'ready')
        assert not page.evaluate('dexDesktop.snapshot().raf')
        print(event+': selected line and response ID match renderer; exit and idle passed',flush=True)
    assert not errors,errors
    browser.close()
print('13 skills retained; no JavaScript page errors.')
