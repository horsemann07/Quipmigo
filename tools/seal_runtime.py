"""Developer-only: regenerate CSP script hash and integrity manifest after reviewing renderer changes."""
import base64,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'assets/desktop_overlay.html'
s=p.read_text(encoding='utf-8')
s=re.sub(r'<meta http-equiv="Content-Security-Policy" content="[^"]*">','',s,flags=re.I)
scripts=re.findall(r'<script>(.*?)</script>',s,re.S)
if len(scripts)!=1 or len(re.findall(r'<script\b',s,re.I))!=1:raise SystemExit('Expected exactly one reviewed inline script')
h=base64.b64encode(hashlib.sha256(scripts[0].encode()).digest()).decode()
csp=f"default-src 'none'; script-src 'sha256-{h}'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-src 'none'; worker-src 'none'"
s=s.replace('<meta charset="utf-8">',f'<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="{csp}">',1)
p.write_bytes(s.encode())
(ROOT/'assets/runtime-integrity.json').write_text(json.dumps({'file':'assets/desktop_overlay.html','bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()},indent=2)+'\n',encoding='utf-8')
