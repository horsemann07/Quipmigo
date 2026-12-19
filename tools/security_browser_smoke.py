"""CSP negative tests; set local HTML content, never external network."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-gpu']) # test container only
 page=b.new_page(); requests=[]
 def route(r):
  requests.append(r.request.url)
  if r.request.url=='https://quipmigo.invalid/':r.fulfill(status=200,content_type='text/html; charset=utf-8',body=(ROOT/'assets/desktop_overlay.html').read_text(encoding='utf-8'))
  else:r.abort()
 page.route('**/*',route);page.set_content((ROOT/'assets/desktop_overlay.html').read_text(encoding='utf-8'));assert page.evaluate('typeof dexDesktop === "object"')
 result=page.evaluate('''async()=>{let violations=[];document.addEventListener('securitypolicyviolation',e=>violations.push(e.violatedDirective));let s=document.createElement('script');s.textContent='window.__injected=true';document.body.append(s);let remote=document.createElement('script');remote.src='https://blocked.invalid/script.js';document.body.append(remote);let blocked=false;try{await fetch('https://blocked.invalid/data')}catch{blocked=true}await new Promise(r=>setTimeout(r,200));return {injected:!!window.__injected,blocked,violations}}''')
 assert not result['injected'] and result['blocked'],result
 assert any('script-src' in v for v in result['violations']) and 'connect-src' in result['violations'],result
 assert requests==[],requests
 assert not page.evaluate('dexDesktop.snapshot().raf');print('PASS: inline injection, external script and fetch blocked by CSP; no network requests observed; idle animation stopped.');b.close()
