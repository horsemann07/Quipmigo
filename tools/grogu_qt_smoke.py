"""Real Qt WebEngine CPU paint/lifecycle smoke. No native Windows compositing claim."""
import json,os,sys,time
from pathlib import Path
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtCore import QUrl
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineWidgets import QWebEngineView
app=QApplication([]);view=QWebEngineView();view.resize(1000,600)
view.page().setBackgroundColor(QColor(0,0,0,0));view.show()
url=QUrl.fromLocalFile(str(Path(__file__).resolve().parents[1]/'assets/desktop_overlay.html'));url.setFragment('cpu');view.load(url)
def js(expr):
 results=[];view.page().runJavaScript(expr,results.append);end=time.monotonic()+20
 while not results and time.monotonic()<end:app.processEvents();time.sleep(.02)
 assert results,expr
 return results[0]
def wait(expr,timeout=30):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  if js(expr):return
  app.processEvents();time.sleep(.08)
 raise AssertionError(expr)
wait('typeof window.dexDesktop==="object"')
payload=dict(character='grogu',event='water',entrance='random',language='all',humour='all',speed='2',joke_text='Water reminder test')
assert js('dexDesktop.start('+json.dumps(payload)+')')
wait('dexDesktop.snapshot().mode==="talk"')
assert 'CPU 3D' in js('dexDesktop.snapshot().backend')
assert js('dexDesktop.snapshot().line==="Water reminder test"')
wait("""(()=>{const c=document.getElementById('grogu-desktop-canvas'),a=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let opaque=0,empty=0;for(let i=3;i<a.length;i+=4){if(a[i]===255)opaque++;if(a[i]===0)empty++;}return opaque>500&&empty>10000})()""")
assert js('dexDesktop.respond("done","test","Done test")')
wait('dexDesktop.snapshot().mode==="ready"')
assert js('!dexDesktop.snapshot().raf && document.getElementById("grogu-desktop-canvas").style.visibility==="hidden"')
# Existing character still starts after switching back.
payload.update(character='spider')
assert js('dexDesktop.start('+json.dumps(payload)+')')
assert js('dexDesktop.stop()')
view.close();app.processEvents()
print('PASS: real Qt WebEngine CPU animation, transparent pixels, visible model, dialogue, response, exit, idle and Spider-Man switch.')
