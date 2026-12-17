"""Adapt the approved standalone lab into a transparent, local-only renderer."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'playground/Spider-Man-Cinematic.html').read_text(encoding='utf-8')
css='''<style id="desktop-css">html,body,main,.layout,.layout>section,.stage{background:transparent!important;margin:0!important;padding:0!important;border:0!important;border-radius:0!important;box-shadow:none!important;width:100%!important;height:100%!important;max-width:none!important;min-height:0!important;aspect-ratio:auto!important;overflow:hidden!important} .layout{display:block!important} header,.side,.dialog,.stats,.foot,.state,.roster,.top,.hud,#scrub,label{display:none!important}.stage:before{display:none!important}canvas{display:block!important;width:100%!important;height:100%!important}#error{display:none!important}</style>'''
s=s.replace('</head>',css+'</head>',1)
def replace(a,b):
 global s
 assert a in s,a[:100]
 s=s.replace(a,b,1)
replace("const gl=cv.getContext('webgl2',{alpha:true,antialias:true}), ctx=gl?null:cv.getContext('2d');", "const gl=location.hash==='#cpu'?null:cv.getContext('webgl2',{alpha:true,antialias:true}), ctx=gl?null:cv.getContext('2d');")
# Throttle rendering, never spin RAF while idle. No need to modify approved pose physics.
replace('function frame(now){let dt=', 'let desktopRAF=0;let desktopPaint=0;function frame(now){desktopRAF=0;let dt=')
replace("if(mode!=='ready'&&mode!=='scrub'){draw(current);", "if(mode!=='ready'&&mode!=='scrub'&&now-desktopPaint>=(gl?1000/60:1000/24)-1){desktopPaint=now;draw(current);")
replace("}requestAnimationFrame(frame)}\n$('scrub')", "}if(mode!=='ready')desktopRAF=requestAnimationFrame(frame)}\n$('scrub')")
replace("current={root:[0,0,0,12],pose:pose('idle',0),anchor:null};draw(current);requestAnimationFrame(frame);", "current=null;draw(null);")
# CSS hides the lab DOM; the native host displays only the reminder popup. Bridge is data-only.
bridge='''
window.dexDesktop={
 start(o){if(mode!=='ready')return false;if(!Object.hasOwn(titles,o.event)||!['water','morning','evening','entertainment'].includes(o.event))return false;if(o.entrance!=='random'&&!Object.hasOwn(DATA.scenes,o.entrance))return false;if(!['all','en','hi-Latn'].includes(o.language)||!['all','friendly','savage'].includes(o.humour)||!['0.5','1','2'].includes(String(o.speed)))return false;$('event').value=o.event;$('entrance').value=o.entrance;$('language').value=o.language;$('humour').value=o.humour;$('speed').value=String(o.speed);play();if(!desktopRAF)desktopRAF=requestAnimationFrame(frame);return true},
 respond(a){if(mode!=='talk'||!['done','snooze','dismiss'].includes(a))return false;respond(a);return true},
 stop(){stop();if(desktopRAF)cancelAnimationFrame(desktopRAF);desktopRAF=0;return true},
 snapshot(){let r=current?.root;let w=cv.clientWidth,h=cv.clientHeight,hx=Math.max(5.3,3.15*w/h);return {mode,event,scene,backend:gl?'WebGL2':'CPU 3D',phase:current?.phase||'',title:$('title').textContent,line:$('line').textContent,dialog:$('dialog').style.display==='block',persistent,raf:!!desktopRAF,root:r?{x:.5+r[0]/(2*hx),y:.5-(r[1]+1.1-2.25)/6.3}:null,skills:Object.keys(DATA.scenes)}}
};
'''
s=s.replace('</script>',bridge+'</script>',1)
(ROOT/'assets/desktop_overlay.html').write_text(s,encoding='utf-8')
print('Generated transparent desktop renderer from approved lab.')
# Apply V0.8 authored comedy bank and movement support.
import build_comedy
build_comedy.main()
