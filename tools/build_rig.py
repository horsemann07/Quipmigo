"""Generate a local procedural articulated 3D rig and GLB with keyed motions.
No third-party mesh assets. Stylized engineering proxy; not an approved model.
"""
import json, math, struct, pathlib
from math import sin,cos,pi
ROOT=pathlib.Path(__file__).resolve().parents[1]
J=[]; P=[]
def joint(name,parent,t):
    J.append(dict(name=name,parent=parent,t=t)); return len(J)-1
root=joint('pelvis',-1,[0,1.06,0]); torso=joint('chest',root,[0,.18,0]); head=joint('head',torso,[0,.55,0])
for side,s in [('L',-1),('R',1)]:
    a=joint('shoulder_'+side,torso,[s*.28,.4,0]); e=joint('elbow_'+side,a,[0,-.34,0]); h=joint('wrist_'+side,e,[0,-.32,0]);
    a=joint('hip_'+side,root,[s*.145,-.04,0]); e=joint('knee_'+side,a,[0,-.45,0]); h=joint('ankle_'+side,e,[0,-.45,0]);
nameidx={x['name']:i for i,x in enumerate(J)}
# Material colors chosen for readable stylized proxy.
red=[.80,.025,.065]; blue=[.035,.12,.33]; navy=[.012,.023,.047]; white=[.92,.97,1]; black=[.019,.022,.033]; gold=[.85,.19,.07]
def sphere(j,c,s,col,nu=20,nv=12):
    v=[]; n=[]; idx=[]
    for a in range(nv+1):
        th=pi*a/nv
        for b in range(nu+1):
            ph=2*pi*b/nu; q=[sin(th)*cos(ph),cos(th),sin(th)*sin(ph)]; v.extend([c[k]+s[k]*q[k] for k in range(3)]); nn=[q[k]/s[k] for k in range(3)]; l=math.sqrt(sum(x*x for x in nn)); n.extend(x/l for x in nn)
    for a in range(nv):
        for b in range(nu):
            i=a*(nu+1)+b; idx.extend([i,i+1,i+nu+1,i+1,i+nu+2,i+nu+1])
    P.append(dict(j=j,v=v,n=n,i=idx,c=col))
def tube(j,a,b,r1,r2,col,nu=18):
    # oriented tube, smooth normals, end caps hidden in adjacent joints
    d=[b[k]-a[k] for k in range(3)]; length=math.sqrt(sum(x*x for x in d)); d=[x/length for x in d]; ref=[0,0,1] if abs(d[2])<.9 else [0,1,0]
    cross=lambda u,v:[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
    u=cross(d,ref); l=math.sqrt(sum(x*x for x in u));u=[x/l for x in u];w=cross(d,u)
    v=[];n=[];idx=[]
    for c,r in [(a,r1),(b,r2)]:
        for i in range(nu+1):
            t=2*pi*i/nu; q=[cos(t)*u[k]+sin(t)*w[k] for k in range(3)];v.extend(c[k]+r*q[k] for k in range(3));n.extend(q)
    for i in range(nu):idx.extend([i,i+1,i+nu+1,i+1,i+nu+2,i+nu+1])
    P.append(dict(j=j,v=v,n=n,i=idx,c=col))
def line(j,a,b,r=.008,c=black):tube(j,a,b,r,r,c,8)
sphere(root,[0,.03,0],[.245,.205,.145],blue)
sphere(torso,[0,.22,0],[.31,.36,.175],blue)
sphere(torso,[0,.32,.064],[.285,.25,.13],red)
sphere(torso,[0,.02,.07],[.18,.24,.11],red)
sphere(head,[0,.115,0],[.195,.238,.175],red,32,20)
# Raised black eye surrounds and white lens polygons on curved face.
def eye(sign,scale,col):
    pts=[(.032,.15),(.163,.225),(.17,.14),(.133,.095),(.079,.091),(.04,.115)]
    cx=.10;cy=.153; pts=[(sign*(cx+(x-cx)*scale),cy+(y-cy)*scale) for x,y in pts]
    v=[];n=[];idx=[]
    for x,y in [(sign*cx,cy)]+pts:
        z=.175*math.sqrt(max(.08,1-(x/.195)**2-((y-.115)/.238)**2))+.009+(1-scale)*.019
        v.extend([x,y,z]);n.extend([0,0,1])
    for k in range(1,len(pts)+1):idx.extend([0,k,1+k%len(pts)])
    P.append(dict(j=head,v=v,n=n,i=idx,c=col))
for s in [-1,1]:eye(s,1.16,black);eye(s,.87,white)
# Mask web pattern follows the ellipsoid, drawn on all sides.
def mask(theta,phi):return [.199*sin(theta)*cos(phi),.115+.242*cos(theta),.179*sin(theta)*sin(phi)]
for k in range(12):
    ph=k*2*pi/12
    for i in range(18):line(head,mask(.14+i*2.84/18,ph),mask(.14+(i+1)*2.84/18,ph),.0037,navy)
for th in [.42,.80,1.18,1.57,1.97,2.36,2.72]:
    for k in range(48):line(head,mask(th,k*2*pi/48),mask(th,(k+1)*2*pi/48),.0032,navy)
# Chest emblem, raised above chest, no external texture.
sphere(torso,[0,.32,.198],[.035,.073,.014],black,12,10)
sphere(torso,[0,.39,.195],[.022,.027,.012],black,12,8)
for s in [-1,1]:
    for k in range(4):
        a=[s*.018,.35-k*.025,.20];b=[s*(.065+k*.005),.39-k*.043,.195];c=[s*(.092+k*.005),.41-k*.047,.173];line(torso,a,b,.007);line(torso,b,c,.007)
for side,s in [('L',-1),('R',1)]:
    a,e,h=[nameidx[x+'_'+side] for x in ('shoulder','elbow','wrist')]
    sphere(a,[0,-.04,0],[.13,.15,.118],red);sphere(a,[0,-.185,0],[.098,.18,.099],blue);sphere(e,[0,0,0],[.084,.092,.08],blue);sphere(e,[0,-.17,0],[.079,.179,.076],red);sphere(h,[0,-.035,0],[.075,.093,.048],red)
    # thumb and hand shape, not individually rigged fingers
    sphere(h,[s*.065,-.02,.025],[.025,.06,.026],red,12,10)
    a,e,h=[nameidx[x+'_'+side] for x in ('hip','knee','ankle')]
    sphere(a,[0,-.14,0],[.126,.26,.126],blue);sphere(e,[0,0,0],[.096,.115,.10],blue);sphere(e,[0,-.21,0],[.086,.24,.084],red);sphere(h,[0,-.027,.068],[.087,.075,.15],red)
# Each pose uses Euler degrees, x flexion, y twist, z abduction. All unspecified joints zero.
def pose(**kw):return kw
idle=pose(shoulder_L=[0,0,-12],shoulder_R=[0,0,12],elbow_L=[-15,0,0],elbow_R=[-15,0,0])
web=pose(chest=[-10,20,0],head=[-12,0,0],shoulder_L=[-145,0,-30],elbow_L=[-20,0,0],shoulder_R=[35,0,45],elbow_R=[-65,0,0],hip_L=[-55,0,-14],knee_L=[75,0,0],hip_R=[25,0,12],knee_R=[65,0,0])
web2=pose(chest=[-8,-15,0],head=[-8,0,0],shoulder_L=[-150,0,-22],elbow_L=[-8,0,0],shoulder_R=[-105,0,20],elbow_R=[-32,0,0],hip_L=[-20,0,-20],knee_L=[35,0,0],hip_R=[-65,0,22],knee_R=[90,0,0])
reach=pose(chest=[0,8,0],shoulder_L=[-165,0,-10],elbow_L=[-12,0,0],shoulder_R=[-150,0,12],elbow_R=[-25,0,0],hip_L=[-18,0,-12],knee_L=[24,0,0],hip_R=[20,0,12],knee_R=[38,0,0])
tuck=pose(chest=[30,0,0],head=[20,0,0],shoulder_L=[-45,0,-20],shoulder_R=[-45,0,20],elbow_L=[-100,0,0],elbow_R=[-100,0,0],hip_L=[-100,0,-20],hip_R=[-100,0,20],knee_L=[130,0,0],knee_R=[130,0,0])
land=pose(chest=[35,0,0],head=[-20,0,0],shoulder_L=[-40,0,-36],elbow_L=[-12,0,0],shoulder_R=[25,0,45],elbow_R=[-45,0,0],hip_L=[-77,0,-32],hip_R=[-62,0,35],knee_L=[106,0,0],knee_R=[102,0,0],ankle_L=[-25,0,0],ankle_R=[-30,0,0])
wave=pose(chest=[0,-8,0],head=[0,12,-8],shoulder_L=[-20,0,-18],elbow_L=[-40,0,0],shoulder_R=[-80,0,52],elbow_R=[-85,0,0],wrist_R=[0,0,25])
point=pose(chest=[0,14,0],head=[0,-10,8],shoulder_L=[-12,0,-16],elbow_L=[-25,0,0],shoulder_R=[-80,0,18],elbow_R=[-15,0,0])
shrug=pose(head=[0,0,-14],shoulder_L=[-25,0,-65],shoulder_R=[-25,0,65],elbow_L=[-100,0,0],elbow_R=[-100,0,0])
face=pose(chest=[10,0,0],head=[20,-12,0],shoulder_R=[-130,0,18],elbow_R=[-72,0,0],shoulder_L=[-5,0,-12])
clap=pose(shoulder_L=[-70,0,20],shoulder_R=[-70,0,-20],elbow_L=[-50,0,0],elbow_R=[-50,0,0])
clapout=pose(shoulder_L=[-65,0,-30],shoulder_R=[-65,0,30],elbow_L=[-55,0,0],elbow_R=[-55,0,0])
crawl1=pose(chest=[12,-15,0],head=[-15,0,0],shoulder_L=[-145,0,-28],elbow_L=[-25,0,0],shoulder_R=[-65,0,45],elbow_R=[-75,0,0],hip_L=[-35,0,-37],knee_L=[80,0,0],hip_R=[-85,0,35],knee_R=[115,0,0])
crawl2=pose(chest=[12,15,0],head=[-15,0,0],shoulder_R=[-145,0,28],elbow_R=[-25,0,0],shoulder_L=[-65,0,-45],elbow_L=[-75,0,0],hip_R=[-35,0,37],knee_R=[80,0,0],hip_L=[-85,0,-35],knee_L=[115,0,0])
def walk(s):return pose(chest=[3,s*9,0],shoulder_L=[s*35,0,-9],shoulder_R=[-s*35,0,9],elbow_L=[-30,0,0],elbow_R=[-30,0,0],hip_L=[-s*38,0,0],hip_R=[s*38,0,0],knee_L=[45 if s<0 else 7,0,0],knee_R=[45 if s>0 else 7,0,0])
# Clips local motion only. Scene timeline drives position, orientation, and web anchors.
clips={
'idle':[(0,idle),(.6,pose(**{**idle,'chest':[2,3,0],'head':[0,8,3]})),(1.2,idle)],
'web_swing':[(0,reach),(.35,web),(.82,web2),(1.3,web),(1.7,reach)],
'web_zip':[(0,idle),(.22,point),(.4,reach),(.8,web2),(1.1,tuck)],
'web_descent':[(0,pose(shoulder_L=[-40,0,-20],shoulder_R=[-30,0,25],elbow_L=[-70,0,0],elbow_R=[-85,0,0],hip_L=[-8,0,-5],knee_L=[10,0,0],hip_R=[-15,0,8],knee_R=[20,0,0])),(.6,pose(shoulder_L=[-45,0,-25],shoulder_R=[-90,0,35],elbow_L=[-55,0,0],elbow_R=[-55,0,0],hip_L=[-8,0,-5],knee_L=[10,0,0],hip_R=[-15,0,8],knee_R=[20,0,0])),(1.2,pose(shoulder_L=[-40,0,-20],shoulder_R=[-30,0,25],elbow_L=[-70,0,0],elbow_R=[-85,0,0],hip_L=[-8,0,-5],knee_L=[10,0,0],hip_R=[-15,0,8],knee_R=[20,0,0]))],
'crawl':[(0,crawl1),(.36,crawl2),(.72,crawl1)],
'run':[(0,walk(1)),(.22,walk(-1)),(.44,walk(1))],
'walk':[(0,walk(1)),(.42,walk(-1)),(.84,walk(1))],
'flip':[(0,reach),(.27,tuck),(.65,tuck),(.95,land)],
'land':[(0,tuck),(.22,land),(.55,land),(1.05,idle)],
'wave':[(0,idle),(.35,wave),(.65,{**wave,'wrist_R':[0,0,-24]}),(.95,wave),(1.25,idle)],
'point':[(0,idle),(.35,point),(.85,point),(1.2,idle)],
'shrug':[(0,idle),(.4,shrug),(.9,shrug),(1.3,idle)],
'facepalm':[(0,idle),(.4,face),(1.1,face),(1.55,idle)],
'clap':[(0,idle),(.3,clapout),(.5,clap),(.7,clapout),(.9,clap),(1.1,idle)],
'celebrate':[(0,idle),(.25,reach),(.55,web2),(.9,reach),(1.25,idle)],
'peek':[(0,idle),(.4,{**idle,'head':[0,-28,12],'chest':[0,-15,15]}),(.8,idle)],
}
# actual stage coordinates relative to panel. Each segment [clip, seconds, start(x,y,roll,yaw), end, path, webAnchor]
# y is offset from normal standing baseline; world units, z stays 0.
S=lambda clip,d,a,b,path='linear',anchor=None:dict(clip=clip,d=d,a=a,b=b,path=path,anchor=anchor)
# Landing compresses root height, then rises. Each sequence finishes in a reminder pose.
def landing(x,roll=0,yaw=0):return [S('land',1.05,[x,-.36,roll,yaw],[x,0,0,0],'rise')]
scenes={
 'swing_left': [S('web_swing',2.2,[-6,2.6,-35,45],[-.9,.8,18,0],'arc',[-2.1,4.25]),S('flip',.95,[-.9,.8,18,0],[1.1,-.36,360,0],'hop')]+landing(1.1),
 'swing_right':[S('web_swing',2.2,[6,2.6,35,-45],[.9,.8,-18,0],'arc',[2.1,4.25]),S('flip',.95,[.9,.8,-18,0],[-1.1,-.36,-360,0],'hop')]+landing(-1.1),
 'upside_down':[S('web_descent',2.5,[0,6,180,0],[0,1.4,180,0],'ease',[0,5.5])],
 'hero_drop':[S('flip',1.4,[1,5,-25,30],[1,-.36,0,0],'drop')]+landing(1),
 'wall_left':[S('crawl',2.1,[-5,-.2,-12,65],[-4.6,1.2,-12,65],'linear'),S('flip',1,[-4.6,1.2,-12,65],[-.6,-.36,0,0],'hop')]+landing(-.6),
 'wall_right':[S('crawl',2.1,[5,-.2,12,-65],[4.6,1.2,12,-65],'linear'),S('flip',1,[4.6,1.2,12,-65],[.6,-.36,0,0],'hop')]+landing(.6),
 'web_zip':[S('web_zip',1.45,[-6,.9,0,65],[1.7,.8,0,0],'ease',[3.5,3.5]),S('flip',.8,[1.7,.8,0,0],[.5,-.36,360,0],'hop')]+landing(.5),
 'slingshot':[S('web_swing',.7,[-5,.2,0,60],[-5.6,.4,-12,60],'ease',[-3.5,3.9]),S('flip',1.25,[-5.6,.4,-12,60],[.8,-.36,360,0],'hop',[3.2,4.1])]+landing(.8),
 'backflip':[S('run',1.3,[6,0,0,-80],[2,0,0,-80],'linear'),S('flip',1.15,[2,0,0,-80],[-.5,-.36,360,0],'hop')]+landing(-.5),
 'peek':[S('peek',1.1,[-5.6,0,0,30],[-4.5,0,0,25],'ease'),S('walk',2.1,[-4.5,0,0,75],[-.8,0,0,0],'linear')],
 'ceiling':[S('crawl',2.1,[-5,3.6,180,0],[0,3.6,180,0],'linear'),S('web_descent',1.8,[0,3.6,180,0],[0,1.4,180,0],'ease',[0,5.5])],
 'run_slide':[S('run',1.8,[6,0,0,-80],[1.5,-.25,0,-80],'linear'),S('land',1.05,[1.5,-.25,0,-80],[0,0,0,0],'rise')],
 'acrobatics':[S('flip',1.2,[-6,.7,0,55],[-2.8,.3,360,30],'hop'),S('flip',1.15,[-2.8,.3,0,30],[.7,-.36,360,0],'hop')]+landing(.7),
}
# Compress geometry by joint/color (many web lines) for fewer GPU draws.
merged={}
for p in P:
    key=(p['j'],tuple(p['c'])); q=merged.setdefault(key,dict(j=p['j'],v=[],n=[],i=[],c=p['c']));off=len(q['v'])//3;q['v']+=p['v'];q['n']+=p['n'];q['i'] += [i+off for i in p['i']]
P=list(merged.values())
data=dict(joints=J,parts=P,clips=clips,scenes=scenes)
(ROOT/'assets/rig.json').write_text(json.dumps(data,separators=(',',':')), encoding='utf-8')
# export matching hierarchy, meshes and joint animation channels as valid GLB 2.0
buf=bytearray(); views=[]; access=[]; materials=[]; meshes=[]; nodes=[dict(name=j['name'],translation=j['t'],children=[]) for j in J]
def accessor(vals,fmt,kind,components,target=None,bounds=False):
    while len(buf)%4:buf.append(0)
    off=len(buf); b=struct.pack('<'+fmt*len(vals),*vals);buf.extend(b); view=dict(buffer=0,byteOffset=off,byteLength=len(b));
    if target:view['target']=target
    views.append(view); acc=dict(bufferView=len(views)-1,componentType={'f':5126,'I':5125}[fmt],count=len(vals)//components,type=kind)
    if bounds:acc.update(min=[min(vals[k::components]) for k in range(components)],max=[max(vals[k::components]) for k in range(components)])
    access.append(acc);return len(access)-1
for i,j in enumerate(J):
    if j['parent']>=0:nodes[j['parent']]['children'].append(i)
for p in P:
    materials.append(dict(pbrMetallicRoughness=dict(baseColorFactor=p['c']+[1],metallicFactor=.08,roughnessFactor=.57),doubleSided=True))
    meshes.append(dict(primitives=[dict(attributes=dict(POSITION=accessor(p['v'],'f','VEC3',3,34962,True),NORMAL=accessor(p['n'],'f','VEC3',3,34962)),indices=accessor(p['i'],'I','SCALAR',1,34963),material=len(materials)-1)]))
    nodes[p['j']]['children'].append(len(nodes));nodes.append(dict(name=f"mesh_{len(meshes)}",mesh=len(meshes)-1))
def quat(e):
    x,y,z=[v*pi/360 for v in e];return [sin(x)*cos(y)*cos(z)+cos(x)*sin(y)*sin(z),cos(x)*sin(y)*cos(z)-sin(x)*cos(y)*sin(z),cos(x)*cos(y)*sin(z)+sin(x)*sin(y)*cos(z),cos(x)*cos(y)*cos(z)-sin(x)*sin(y)*sin(z)]
animations=[]
for name,frames in clips.items():
    times=accessor([t for t,_ in frames],'f','SCALAR',1,bounds=True);samplers=[];channels=[]
    for i,j in enumerate(J):
        out=accessor([v for _,p in frames for v in quat(p.get(j['name'],[0,0,0]))],'f','VEC4',4)
        samplers.append(dict(input=times,output=out,interpolation='LINEAR'));channels.append(dict(sampler=i,target=dict(node=i,path='rotation')))
    animations.append(dict(name=name,samplers=samplers,channels=channels))
for node in nodes:
    if node.get('children')==[]:node.pop('children')
while len(buf)%4:buf.append(0)
gltf=dict(asset=dict(version='2.0',generator='Quipmigo Task01 procedural proxy'),scene=0,scenes=[dict(nodes=[0])],nodes=nodes,meshes=meshes,materials=materials,animations=animations,accessors=access,bufferViews=views,buffers=[dict(byteLength=len(buf))]);js=json.dumps(gltf,separators=(',',':')).encode();js+=b' '*((-len(js))%4)
(ROOT/'assets/spider_man_proxy.glb').write_bytes(struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(buf))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
print(f'{len(J)} articulated joints; {len(P)} mesh batches; {len(clips)} motion clips; {len(scenes)} sequences')
