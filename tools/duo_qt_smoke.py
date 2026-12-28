"""Real Qt WebEngine CPU rendering + transparency smoke, not native Windows GPU."""
import json,os,time
from pathlib import Path
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtCore import QUrl
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineWidgets import QWebEngineView
app=QApplication([]);view=QWebEngineView();view.resize(1000,650)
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
        app.processEvents();time.sleep(.06)
    raise AssertionError(expr)
wait('typeof window.dexDesktop==="object"')
for id in ('W01','W02','M01','AM01','PM06','W03','W04','W05','W06','M02','T01','C01'):
    o=dict(character='duo',event='water',speed='2',joke_text='Tom: Water break!\nJerry: Test punchline',duo_scene=id)
    assert js('dexDesktop.start('+json.dumps(o)+')')
    wait('dexDesktop.snapshot().mode==="talk"')
    assert 'Canvas 2D' in js('dexDesktop.snapshot().backend')
    wait("""(()=>{const c=document.getElementById('duo-desktop-canvas'),a=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let opaque=0,empty=0;for(let i=3;i<a.length;i+=4){if(a[i]>200)opaque++;if(a[i]===0)empty++;}return opaque>500&&empty>10000})()""")
    if id=='W01' and os.environ.get('DUO_PREVIEW'):
        view.grab().save(os.environ['DUO_PREVIEW'])
        until=time.monotonic()+1.0
        while time.monotonic()<until:app.processEvents();time.sleep(.03)
        view.grab().save(os.environ['DUO_PREVIEW'].replace('.png','-action.png'))
    assert js('dexDesktop.respond("done","test","Nice")')
    wait('dexDesktop.snapshot().mode==="ready"')
    assert js('!dexDesktop.snapshot().raf')
    print('PASS actual Qt CPU',id,flush=True)
view.close();app.processEvents()
