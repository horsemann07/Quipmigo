"""Build an experimental connected skin, joint weights, finger controls, lens morphs and GLB.
Requires numpy and scikit-image only to regenerate; shipped output is standalone.
"""
import json, math, struct
from pathlib import Path
import numpy as np
from skimage.measure import marching_cubes
ROOT=Path(__file__).resolve().parents[1]
r=json.loads((ROOT/'assets/rig.json').read_text(encoding='utf-8')); J=r['joints']; idx={j['name']:i for i,j in enumerate(J)}
# Keep the arms clear of the torso in bind pose to avoid welded armpits.
for j in J:
    if j['name'].startswith('shoulder_'):j['t'][0]=-.38 if j['name'].endswith('_L') else .38
B=[]
for j in J:B.append(np.array(j['t'])+(B[j['parent']] if j['parent']>=0 else 0))
red=[.77,.045,.085]; blue=[.032,.105,.34]; shapes=[]
def ell(j,c,s,col):
    j=idx[j] if isinstance(j,str) else j; shapes.append((j,B[j]+c,np.array(s),col))
def joint(name,parent,t):
    i=len(J);idx[name]=i;J.append(dict(name=name,parent=parent,t=list(t)));B.append(B[parent]+t);return i
ell('pelvis',[0,.015,0],[.222,.21,.135],blue)
ell('chest',[0,.08,0],[.187,.23,.139],red)
ell('chest',[0,.265,0],[.241,.265,.161],red)
ell('chest',[0,.46,0],[.116,.165,.105],red)
ell('head',[0,.115,0],[.195,.238,.175],red)
for side,s in [('L',-1),('R',1)]:
    ell('chest',[s*.245,.40,0],[.145,.093,.095],red)
    ell('shoulder_'+side,[0,-.045,0],[.108,.13,.108],red)
    ell('shoulder_'+side,[0,-.18,0],[.085,.188,.091],blue)
    ell('elbow_'+side,[0,0,0],[.078,.09,.077],blue)
    ell('elbow_'+side,[0,-.16,0],[.071,.18,.077],red)
    wrist=idx['wrist_'+side];ell(wrist,[0,-.035,0],[.071,.084,.042],red)
    for k,name in enumerate(['index','middle','ring','little']):
        x=(k-1.5)*.036; length=[.075,.085,.077,.061][k]
        a=joint(name+'_1_'+side,wrist,[x,-.081,0]);b=joint(name+'_2_'+side,a,[0,-length*.55,0]);ell(a,[0,-length*.22,0],[.015,length*.45,.016],red);ell(b,[0,-length*.23,0],[.014,length*.38,.015],red)
    a=joint('thumb_1_'+side,wrist,[s*.059,-.019,.018]);b=joint('thumb_2_'+side,a,[s*.025,-.035,0]);ell(a,[s*.012,-.017,0],[.023,.039,.023],red);ell(b,[s*.005,-.019,0],[.018,.032,.019],red)
    ell('hip_'+side,[0,-.08,0],[.119,.20,.12],blue);ell('hip_'+side,[0,-.23,0],[.106,.22,.106],blue)
    ell('knee_'+side,[0,0,0],[.085,.103,.085],blue);ell('knee_'+side,[0,-.20,0],[.078,.235,.081],red)
    ell('ankle_'+side,[0,-.025,.067],[.085,.075,.147],red)
# Signed approximate distance, polynomial smooth union, preserving a connected surface.
step=.019; origin=np.array([-.60,-.06,-.27]);end=np.array([.60,2.24,.29]);axes=[np.arange(a,b+step,step,dtype=np.float32) for a,b in zip(origin,end)]
x,y,z=np.meshgrid(*axes,indexing='ij',sparse=True); field=np.full(tuple(map(len,axes)),10,dtype=np.float32)
for j,c,s,col in shapes:
    d=(np.sqrt(((x-c[0])/s[0])**2+((y-c[1])/s[1])**2+((z-c[2])/s[2])**2)-1)*min(s)
    k=.009 if j>=15 else .018; h=np.maximum(k-np.abs(field-d),0)/k;field=np.minimum(field,d)-h*h*k*.25
v,f,_,_=marching_cubes(field,0,spacing=(step,)*3,gradient_direction='ascent');v+=origin
# Orient normals outward by signed volume; calculate area-weighted normals.
vol=np.sum(np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])))/6
if vol<0:f=f[:,[0,2,1]]
n=np.zeros_like(v); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
for k in range(3):np.add.at(n,f[:,k],fn)
n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
# Nearest anatomical primitive, with soft influence near adjacent joints only.
d=np.stack([np.abs((np.linalg.norm((v-c)/s,axis=1)-1)*min(s)) for j,c,s,col in shapes],axis=1);nearest=d.argmin(axis=1)
weights=np.zeros((len(v),len(J))); colors=np.array([s[3] for s in shapes])[nearest]
for k,(j,c,s,col) in enumerate(shapes):
    # use only nearest owner and immediate parent/child; avoid cross-limb contamination
    own=np.array([shapes[t][0] for t in nearest]); allow=(own==j)|(own==J[j]['parent'])|np.array([J[t]['parent']==j for t in own]);weights[:,j]+=np.exp(-d[:,k]**2/.00050)*allow
js=np.argsort(weights,axis=1)[:,-4:][:,::-1]; w=np.take_along_axis(weights,js,axis=1); w/=w.sum(axis=1,keepdims=True)
# Split existing lens geometry by side, provide rotation-driven expressions and preserve original mask pattern/emblem.
parts=[]
for p in r['parts']:
    if p['j']==2 and p['c'][0] in (.019,.92):
        for side,s in [('L',-1),('R',1)]:
            vv=np.array(p['v']).reshape(-1,3);nn=np.array(p['n']).reshape(-1,3); ff=np.array(p['i']).reshape(-1,3); ff=ff[np.sign(vv[ff[:,0],0])==s]; used,inv=np.unique(ff,return_inverse=True); name='lens_'+side
            if name not in idx:joint(name,idx['head'],[s*.10,.153,.12])
            parts.append(dict(j=idx[name],v=(vv[used]-np.array(J[idx[name]]['t'])).ravel().tolist(),n=nn[used].ravel().tolist(),i=inv.ravel().tolist(),c=p['c']))
    elif p['j']==1 and p['c'][0]==.019:parts.append(p)
# Pattern painted into the connected mesh, so it moves with the skin rather than floating over it.
# Curved mask meridians and web rings; matching suit grid on red torso and boots.
for i,(px,py,pz) in enumerate(v):
    if colors[i,0]<.4:continue
    if py>1.78:
        phi=math.atan2(pz,px); theta=math.acos(max(-1,min(1,(py-(B[2][1]+.115))/.238)))
        a=abs(math.sin(phi*6)); b=abs(math.sin((theta+.045*math.cos(phi*12))*8))
        ink=max(math.exp(-(a/.115)**2),math.exp(-(b/.13)**2))
    else:
        # staggered, curving web lines follow the body surface
        ax=math.atan2(pz,px if abs(px)>.001 else .001)
        a=abs(math.sin(ax*5+py*1.5));b=abs(math.sin(py*31+.25*math.cos(ax*10)))
        ink=max(math.exp(-(a/.11)**2),math.exp(-(b/.16)**2))
    colors[i]=colors[i]*(1-.72*ink)+np.array([.025,.028,.048])*.72*ink
# Weight arrays now include two decorative joints; body weights remain valid.
# More expressive local clips, fingers curl and extend by clip type.
clips=r['clips']; base=clips['idle'][0][1]
for name,frames in {'laugh':[(0,base),(.3,{**base,'head':[-15,0,6],'chest':[12,0,0]}),(.6,{**base,'head':[8,0,-6],'chest':[-5,0,0]}),(.9,base)],'thumbs_up':[(0,base),(.35,{**base,'shoulder_R':[-65,0,24],'elbow_R':[-95,0,0]}),(1.2,{**base,'shoulder_R':[-65,0,24],'elbow_R':[-95,0,0]}),(1.5,base)],'slow_clap':[(0,base),(.6,clips['clap'][1][1]),(1.1,clips['clap'][2][1]),(1.7,clips['clap'][3][1]),(2.1,clips['clap'][2][1]),(2.6,base)],'hang_wave':[(t,{**p,'shoulder_R':[-65,0,35],'elbow_R':[-75,0,0],'wrist_R':[0,0,25*math.sin(t*6)]}) for t,p in clips['web_descent']],'hang_facepalm':[(t,{**p,'head':[18,0,8],'shoulder_R':[-105,0,15],'elbow_R':[-78,0,0]}) for t,p in clips['web_descent']]}.items():clips[name]=frames
for name,frames in clips.items():
    for t,p in frames:
        for side in ('L','R'):
            for finger in ('index','middle','ring','little','thumb'):
                curl=18
                if name in ('web_swing','web_zip','web_descent','hang_wave','hang_facepalm'):curl=75 if finger in ('middle','ring') else 8
                elif name=='thumbs_up' and side=='R':curl=8 if finger=='thumb' else 78
                elif name=='point' and side=='R':curl=5 if finger=='index' else 65
                elif name in ('run','crawl','flip','land'):curl=50
                elif name in ('wave','clap','slow_clap'):curl=6
                for k in (1,2):p[f'{finger}_{k}_{side}']=[curl*(1 if k==1 else .8),0,0]
        for side,s in [('L',-1),('R',1)]:p['lens_'+side]=[0,0,s*(10 if name in ('facepalm','slow_clap','hang_facepalm') else -6 if name in ('celebrate','laugh') else 0)]
# Browser data uses shared topology and indexed face color groups. Export connected weighted mesh as one GLB primitive.
skin=dict(v=v.astype(np.float32).ravel().tolist(),n=n.astype(np.float32).ravel().tolist(),i=f.ravel().tolist(),j=js.ravel().tolist(),w=w.astype(np.float32).ravel().tolist(),c=colors.ravel().tolist(),bind=[a.tolist() for a in B]);r['parts']=parts;r['skin']=skin
# two-anchor slingshot, explicit scene metadata
r['scenes']['slingshot'][0]['anchor2']=[-6.2,3.8];r['scenes']['slingshot'][1]['anchor']=None
(ROOT/'assets/cinematic_rig.json').write_text(json.dumps(r,separators=(',',':')), encoding='utf-8')
# GLB: skeleton + skin with inverse binds, color per vertex, decorations + animation tracks.
buf=bytearray();views=[];access=[];materials=[];meshes=[];nodes=[dict(name=j['name'],translation=j['t'],children=[]) for j in J]
def acc(vals,kind,ct=5126,target=None,bounds=False):
    a=np.asarray(vals,dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[ct]); width={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[kind];a=a.reshape(-1,width)
    while len(buf)%4:buf.append(0)
    off=len(buf);buf.extend(a.tobytes());view=dict(buffer=0,byteOffset=off,byteLength=a.nbytes)
    if target:view['target']=target
    views.append(view); q=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=kind)
    if bounds:q.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
    access.append(q);return len(access)-1
def mat(c):materials.append(dict(pbrMetallicRoughness=dict(baseColorFactor=list(c)+[1],metallicFactor=.05,roughnessFactor=.48),doubleSided=True));return len(materials)-1
for i,j in enumerate(J):
    if j['parent']>=0:nodes[j['parent']]['children'].append(i)
mesh=dict(primitives=[dict(attributes=dict(POSITION=acc(v,'VEC3',target=34962,bounds=True),NORMAL=acc(n,'VEC3',target=34962),COLOR_0=acc(colors,'VEC3',target=34962),JOINTS_0=acc(js,'VEC4',5123,34962),WEIGHTS_0=acc(w,'VEC4',target=34962)),indices=acc(f,'SCALAR',5125,34963),material=mat([1,1,1]))]);meshes.append(mesh);skin_node=len(nodes);nodes.append(dict(name='Connected_body',mesh=0,skin=0))
for p in parts:
    meshes.append(dict(primitives=[dict(attributes=dict(POSITION=acc(p['v'],'VEC3',target=34962,bounds=True),NORMAL=acc(p['n'],'VEC3',target=34962)),indices=acc(p['i'],'SCALAR',5125,34963),material=mat(p['c']))]));nodes[p['j']]['children'].append(len(nodes));nodes.append(dict(name='detail_'+str(len(meshes)),mesh=len(meshes)-1))
inv=[]
for b in B:
    m=np.eye(4);m[:3,3]=-b;inv.append(m.T.ravel())
skins=[dict(name='Quipmigo connected body',inverseBindMatrices=acc(inv,'MAT4'),joints=list(range(len(J))),skeleton=0)]
def quat(e):
    x,y,z=[a*math.pi/360 for a in e];s,c=math.sin,math.cos;return [s(x)*c(y)*c(z)+c(x)*s(y)*s(z),c(x)*s(y)*c(z)-s(x)*c(y)*s(z),c(x)*c(y)*s(z)+s(x)*s(y)*c(z),c(x)*c(y)*c(z)-s(x)*s(y)*s(z)]
animations=[]
for name,frames in clips.items():
    ts=acc([t for t,p in frames],'SCALAR',bounds=True);samplers=[];channels=[]
    for i,j in enumerate(J):
        samplers.append(dict(input=ts,output=acc([quat(p.get(j['name'],[0,0,0])) for t,p in frames],'VEC4'),interpolation='LINEAR'));channels.append(dict(sampler=i,target=dict(node=i,path='rotation')))
    animations.append(dict(name=name,samplers=samplers,channels=channels))
for n0 in nodes:
    if n0.get('children')==[]:n0.pop('children')
while len(buf)%4:buf.append(0)
g=dict(asset=dict(version='2.0',generator='Quipmigo experimental connected skin'),scene=0,scenes=[dict(nodes=[0,skin_node])],nodes=nodes,meshes=meshes,skins=skins,materials=materials,animations=animations,accessors=access,bufferViews=views,buffers=[dict(byteLength=len(buf))]);b=json.dumps(g,separators=(',',':')).encode();b+=b' '*((-len(b))%4);(ROOT/'assets/spider_man_cinematic.glb').write_bytes(struct.pack('<4sII',b'glTF',2,28+len(b)+len(buf))+struct.pack('<I4s',len(b),b'JSON')+b+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
print(f'{len(J)} joints; {len(v)} vertices, {len(f)} triangles; {len(clips)} clips')
