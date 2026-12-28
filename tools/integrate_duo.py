"""Append the duo renderer to an existing, reviewed Character 02 renderer and seal it."""
from pathlib import Path
import subprocess, sys
root=Path(__file__).resolve().parents[1]
p=root/'assets/desktop_overlay.html'
s=p.read_text(encoding='utf-8')
a='// DUO_INTEGRATION_BEGIN';b='// DUO_INTEGRATION_END'
if a in s:
    if s.count(a)!=1 or s.count(b)!=1:raise SystemExit('Partial duo integration')
    start=s.index(a);end=s.index(b,start)+len(b);s=s[:start]+s[end:].lstrip('\r\n')
if '// GROGU_INTEGRATION_END' not in s or s.count('</script>')!=1:raise SystemExit('Character 02 must be installed first.')
marker='// HOST_DIALOGUE_BEGIN' if '// HOST_DIALOGUE_BEGIN' in s else '</script>'
s=s.replace(marker,(root/'tools/duo_desktop.js').read_text(encoding='utf-8')+'\n'+marker,1)
if '// HOST_DIALOGUE_BEGIN' not in s and (root/'tools/host_dialogue_bridge.js').is_file():
    s=s.replace('</script>',(root/'tools/host_dialogue_bridge.js').read_text(encoding='utf-8')+'\n</script>',1)
p.write_bytes(s.encode('utf-8'))
subprocess.run([sys.executable,str(root/'tools/seal_runtime.py')],check=True)
