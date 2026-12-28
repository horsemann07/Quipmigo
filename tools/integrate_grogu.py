"""Reapply the reviewed character integration after rebuilding the base renderer."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[1]
p=root/'assets/desktop_overlay.html'
s=p.read_text(encoding='utf-8')
start='// GROGU_INTEGRATION_BEGIN';end='// GROGU_INTEGRATION_END'
if start in s:
    a=s.index(start);b=s.index(end,a)+len(end)
    s=s[:a]+s[b:].lstrip('\r\n')
if 'window.dexDesktop={' not in s or s.count('</script>')!=1:
    raise SystemExit('Unexpected base renderer: integration not applied')
marker='// DUO_INTEGRATION_BEGIN' if '// DUO_INTEGRATION_BEGIN' in s else '</script>'
s=s.replace(marker,(root/'tools/grogu_desktop.js').read_text(encoding='utf-8')+'\n'+marker,1)
p.write_bytes(s.encode('utf-8'))
subprocess.run([sys.executable,str(root/'tools/seal_runtime.py')],check=True)
