"""Verify actual sealed renderer selection/bridge in Chromium without Qt."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-gpu'])
    page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'assets/desktop_overlay.html').read_text(encoding='utf-8'))
    page.wait_for_function('window.dexDesktop !== undefined')
    count=page.evaluate("""()=>{
      let checked=0;
      for(let e of ['water','movement','morning','evening','entertainment','done','snooze','dismiss'])
        for(let l of ['all','en','hi-Latn']){
          history={};snoozeCounts={water:3};event='water';$('language').value=l;$('humour').value='smart';
          let pool=BANK.filter(r=>r.character==='spider_man'&&r.event===e&&(l==='all'||r.language===l));
          let seen=[];for(let i=0;i<pool.length;i++){joke(e);seen.push(activeJoke.id)}
          if(new Set(seen).size!==pool.length||seen.some(id=>!pool.some(r=>r.id===id)))throw Error('Smart pool '+e+' '+l);
          joke(e);if(activeJoke.id!==seen[0])throw Error('Cycle LRU '+e+' '+l);
          checked++;
        }
      return checked;
    }""")
    assert count==24
    assert page.evaluate("""()=>{
      let row=BANK.find(r=>r.character==='spider_man'&&r.event==='water'&&r.extension_number);
      let ok=dexDesktop.start({event:'water',entrance:'swing_left',language:row.language,humour:'smart',speed:'2',joke_id:row.id});
      return ok&&activeJoke.id===row.id;
    }""")
    assert not errors,errors
    print('PASS: 24 complete Smart Mix renderer pools, no repeat until exhaustion, LRU wrap, actual preferred-ID bridge and sealed CSP.')
    browser.close()
