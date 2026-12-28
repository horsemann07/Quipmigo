// GROGU_INTEGRATION_BEGIN
(function(){
"use strict";
const spider=window.dexDesktop;
let grogu=null, active="spider";
function createGrogu(){

"use strict";
const motions=[
["Floating pod entrance",3,"Varied left, right or top entry with a soft stop."],
["Force levitation",4,"Closed eyes, extended arms and floating stones follow a gentle upward motion."],
["Floating descent",3,"Descends from above, arms stabilizing the landing onto the pod."],
["Curious peek",2.6,"Looks around the right edge, blinks, then retreats."],
["Cute walking",5,"Ground-contact stance, swinging feet and soft start / stop."],
["Force jump",2.5,"Anticipation crouch, airborne arc and soft landing."],
["Meditation",5,"Cross-legged hover with closed eyes and glowing orbit rings."],
["Mischievous reaction",2.7,"Side glance, playful wink, tilted head and perked antennae."],
["Cookie break",4,"Anticipation, hand-to-mouth contact, bite, chewing and a blink."],
["Water break",4,"Reaches, lifts the cup to the mouth, tilts for a sip and lowers it."],
["Sleep mode",5,"Settles into the pod, closes eyes and breathes slowly."],
["Celebration",6,"Bounces with raised arms amid full-stage confetti and stars."],
["Floating exit",3,"Settles into the pod and exits left, right or upward."]
];
let canvas=document.createElement("canvas"), gl=location.hash==="#cpu"?null:canvas.getContext("webgl",{alpha:true,antialias:true,premultipliedAlpha:false,preserveDrawingBuffer:false}), ctx=null;
const I=()=>new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
function mul(a,b){let o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)for(let k=0;k<4;k++)o[c*4+r]+=a[k*4+r]*b[c*4+k];return o}
function T(x,y,z){let m=I();m[12]=x;m[13]=y;m[14]=z;return m}function S(x,y,z){let m=I();m[0]=x;m[5]=y;m[10]=z;return m}
function X(a){let m=I(),c=Math.cos(a),s=Math.sin(a);m[5]=c;m[6]=s;m[9]=-s;m[10]=c;return m}
function Y(a){let m=I(),c=Math.cos(a),s=Math.sin(a);m[0]=c;m[2]=-s;m[8]=s;m[10]=c;return m}
function Z(a){let m=I(),c=Math.cos(a),s=Math.sin(a);m[0]=c;m[1]=s;m[4]=-s;m[5]=c;return m}
const compose=(...m)=>m.reduce(mul), TAU=Math.PI*2, mix=(a,b,t)=>a+(b-a)*t, clamp=(x)=>Math.max(0,Math.min(1,x)), ease=x=>{x=clamp(x);return x*x*(3-2*x)}, pulse=(t,a,b)=>Math.sin(Math.PI*clamp((t-a)/(b-a))), rgb=h=>[parseInt(h.slice(0,2),16)/255,parseInt(h.slice(2,4),16)/255,parseInt(h.slice(4,6),16)/255];
function lookAt(e,c){let norm=a=>{let l=Math.hypot(...a);return a.map(x=>x/l)},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],z=norm(e.map((v,i)=>v-c[i])),x=norm(cross([0,1,0],z)),y=cross(z,x),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,e),-dot(y,e),-dot(z,e),1])}
function ortho(w,h){return new Float32Array([2/w,0,0,0,0,2/h,0,0,0,0,-2/50,0,0,0,-1,1])}
function meshParam(fn,u,v){const a=[];for(let i=0;i<u;i++)for(let j=0;j<v;j++)for(const [du,dv] of [[0,0],[1,0],[1,1],[0,0],[1,1],[0,1]])a.push(...fn((i+du)/u,(j+dv)/v));return a}
const sphere=meshParam((u,v)=>{let a=u*TAU,b=v*Math.PI,x=Math.cos(a)*Math.sin(b),y=Math.cos(b),z=Math.sin(a)*Math.sin(b);return [x,y,z,x,y,z]},gl?32:12,gl?20:8);
const torus=meshParam((u,v)=>{let a=u*TAU,b=v*TAU,c=Math.cos(a),s=Math.sin(a),q=Math.cos(b),r=Math.sin(b);return [(1+.16*q)*c,.16*r,(1+.16*q)*s,q*c,r,q*s]},gl?40:16,gl?12:6);
// Continuous curved meshes: tapered ear, draped robe and curled cradle shell.
function surface(fn,u=48,v=24,flip=false){
 const normal=(a,b)=>{let e=.0001,A=fn(a+e,b),B=fn(a-e,b),C=fn(a,b+e),D=fn(a,b-e),p=A.map((x,i)=>x-B[i]),q=C.map((x,i)=>x-D[i]),n=[p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0]],l=Math.hypot(...n)||1;return n.map(x=>x/l*(flip?-1:1))};
 return meshParam((a,b)=>[...fn(a,b),...normal(a,b)],u,v)
}
function earPoint(u,v){let t=Math.max(.001,Math.min(.999,u)),a=v*TAU,w=Math.pow(Math.sin(Math.PI*t),.70),y=.005+.20*t+.034*Math.sin(t*Math.PI);return [t,y+.18*w*Math.cos(a),.035*Math.sin(t*Math.PI)+.095*w*Math.sin(a)]}
const ear=surface(earPoint,gl?36:16,gl?22:8,true), robe=surface((u,v)=>{let a=u*TAU,t=v,r=mix(.48,.28,Math.pow(t,.75))+.025*Math.sin(11*a+.8*t)*(1-t)+.013*Math.sin(5*a+2*t);return [r*Math.cos(a),t,r*.77*Math.sin(a)]},gl?52:22,gl?28:10,true);
const collar=surface((u,v)=>{let a=u*TAU,t=v,r=.34+.072*Math.cos(t*TAU);return [r*Math.cos(a),.08*Math.sin(t*TAU)+.035*Math.sin(a*3),r*.78*Math.sin(a)]},gl?42:18,gl?18:8,true);
const shell=surface((u,v)=>{let a=u*TAU,t=v*Math.PI*.51;return [Math.sin(t)*Math.cos(a),-.66*Math.cos(t),.80*Math.sin(t)*Math.sin(a)]},gl?48:20,gl?24:10,true);
function cookieRadius(a,bitten){let d=Math.atan2(Math.sin(a-.78),Math.cos(a-.78));return bitten&&Math.abs(d)<.65?1-.49*Math.cos(d/.65*Math.PI/2):1}
function cookieMesh(bitten){let out=[],n=52;for(let i=0;i<n;i++){let a=i*TAU/n,b=(i+1)*TAU/n,r=cookieRadius(a,bitten),q=cookieRadius(b,bitten),A=[r*Math.cos(a),r*Math.sin(a)],B=[q*Math.cos(b),q*Math.sin(b)];for(let z of [-1,1])for(let P of [[0,0],A,B])out.push(P[0],P[1],z,0,0,z);let m=(a+b)/2;for(let P of [[...A,-1],[...B,-1],[...B,1],[...A,-1],[...B,1],[...A,1]])out.push(...P,Math.cos(m),Math.sin(m),0)}return out}
const cookieFull=cookieMesh(false),cookieBite=cookieMesh(true);
const cube=[];for(let axis=0;axis<3;axis++)for(let sign of [-1,1])for(let [a,b] of [[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]]){let p=[0,0,0],n=[0,0,0];p[axis]=sign;n[axis]=sign;p[(axis+1)%3]=a;p[(axis+2)%3]=b;cube.push(...p,...n)}
let program,loc={},meshes={},vp,draws=0;
function shader(kind,source){let s=gl.createShader(kind);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s}
function init(){if(!gl)return false;program=gl.createProgram();gl.attachShader(program,shader(gl.VERTEX_SHADER,`attribute vec3 p,n;uniform mat4 model,vp;varying vec3 N,P;void main(){vec4 w=model*vec4(p,1.);P=w.xyz;vec3 a=model[0].xyz,b=model[1].xyz,c=model[2].xyz;N=normalize(a*n.x/dot(a,a)+b*n.y/dot(b,b)+c*n.z/dot(c,c));gl_Position=vp*w;}`));gl.attachShader(program,shader(gl.FRAGMENT_SHADER,`precision mediump float;varying vec3 N,P;uniform vec3 color,eye;uniform float glow,alpha;void main(){vec3 n=normalize(N),l=normalize(vec3(-.6,1.,1.)),v=normalize(eye-P);float d=max(dot(n,l),0.);float rim=pow(1.-max(dot(n,v),0.),2.)*.20;float shine= max(0.,.55-dot(color,vec3(.333)))*.55;float spec=pow(max(dot(n,normalize(l+v)),0.),28.)*shine;float fill=max(dot(n,normalize(vec3(.9,.15,-.1))),0.)*.17;float grain=fract(sin(dot(P,vec3(113.7,79.3,96.1)))*43758.54)-.5;vec3 col=color*(.46+.54*d+fill+grain*.035)+vec3(.35,.43,.61)*rim+spec+color*glow;gl_FragColor=vec4(col,alpha);}`));gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));gl.useProgram(program);for(let k of ["model","vp","color","eye","glow","alpha"])loc[k]=gl.getUniformLocation(program,k);loc.p=gl.getAttribLocation(program,"p");loc.n=gl.getAttribLocation(program,"n");for(let [name,arr] of Object.entries({sphere,torus,cube,ear,robe,collar,shell,cookieFull,cookieBite})){let b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(arr),gl.STATIC_DRAW);meshes[name]={b,n:arr.length/6}}gl.enable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.clearColor(0,0,0,0);return true}
function shape(parent,kind,x,y,z,sx,sy,sz,color,rx=0,ry=0,rz=0,g=0,a=1){let m=compose(parent,T(x,y,z),Y(ry),X(rx),Z(rz),S(sx,sy,sz));if(!gl){cpuShapes.push({m,kind,c:typeof color==="string"?rgb(color):color,g,a});return}gl.uniformMatrix4fv(loc.model,false,m);gl.uniform3fv(loc.color,typeof color==="string"?rgb(color):color);gl.uniform1f(loc.glow,g);gl.uniform1f(loc.alpha,a);let q=meshes[kind];gl.bindBuffer(gl.ARRAY_BUFFER,q.b);gl.vertexAttribPointer(loc.p,3,gl.FLOAT,false,24,0);gl.vertexAttribPointer(loc.n,3,gl.FLOAT,false,24,12);gl.enableVertexAttribArray(loc.p);gl.enableVertexAttribArray(loc.n);gl.drawArrays(gl.TRIANGLES,0,q.n);draws++}
const ball=(p,...a)=>shape(p,"sphere",...a), ring=(p,...a)=>shape(p,"torus",...a), block=(p,...a)=>shape(p,"cube",...a);
const C={skin:"91a17b",skinLight:"a0aa84",skinDark:"687a57",ear:"b69a8f",robe:"a58d70",fold:"796750",fur:"c9b69b",furDark:"a89479",nail:"d1c6a7",eye:"201a16",metal:"89949c",rim:"b4bdc2",seat:"4c5148"};
function podAt(x,y,z,tilt=0){
 let p=compose(T(x,y,z),Z(tilt));shape(p,"shell",0,.20,0,1.04,.75,.94,C.metal);ball(p,0,-.16,0,.86,.25,.70,"626d76");
 // Raised curved back, low lip at front and metallic rings
 ball(p,0,.36,-.55,.88,.65,.33,"8a969d");ball(p,0,.34,-.38,.78,.49,.26,"4b5559");
 ball(p,0,.23,0,.82,.10,.63,C.seat);ring(p,0,.23,0,.90,.32,.71,C.rim);ball(p,0,-.23,0,.32,.055,.28,"69c6dc",0,0,0,.48);
 for(let i=0;i<5;i++){let a=(i-2)*.32;ball(p,.81*Math.sin(a),.02,.75*Math.cos(a),.035,.030,.022,i===2?"9fe8e4":"64888c",0,0,0,.35)}
}
function seg(p,A,B,rad,color,r2=rad){let d=B.map((v,i)=>v-A[i]),l=Math.hypot(...d);if(l<.0001)return;let y=d.map(v=>v/l),ref=Math.abs(y[2])>.92?[1,0,0]:[0,0,1],x=[y[1]*ref[2]-y[2]*ref[1],y[2]*ref[0]-y[0]*ref[2],y[0]*ref[1]-y[1]*ref[0]],ll=Math.hypot(...x);x=x.map(v=>v/ll);let z=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]],m=new Float32Array([...x,0,...y,0,...z,0,...A.map((v,i)=>(v+B[i])/2),1]);ball(compose(p,m),0,0,0,rad,l/2+rad*.35,r2,color)}
function brow(p,side,raise){let m=compose(p,T(side*.27,.23+raise,.46),Z(side*-.14));ball(m,0,0,-.015,.22,.036,.061,C.skin);ball(m,0,.068,-.045,.15,.018,.027,"83926f");}
function alien(P){
 let {x,y,z,turn,lean,head,blink,wink,arms,legs,seated,sleep,smile,antenna,squash,prop,propAmount}=P;
 let seat=P.seatBlend??(seated?1:0),breath=P.breath||0;let r=compose(T(x,y-seat*.25,z),Y(turn),Z(lean),X(P.bodyPitch||0),S(1+squash*.10+breath*.005,1-squash*.20+breath*.008,1+squash*.08+breath*.009));
 let upper=compose(r,T(0,-.055*seat,0)),h=compose(upper,T(0,1.57,0),Z(head),Y(P.look||0),X(P.nod||0));
 // Flowing robe over the body, layered hem and textured high collar.
 shape(upper,"robe",0,.15,0,1,.98,1,C.robe);
 ball(upper,0,.98,0,.33,.24,.28,C.robe);shape(upper,"collar",0,1.15,0,1.11,1.5,1.10,C.fur);
 ball(upper,0,1.1,.25,.31,.14,.095,C.fur);for(let i=0;i<20;i++){let a=i*TAU/20;ball(upper,.36*Math.cos(a),1.16+.015*Math.cos(3*a),.28*Math.sin(a),.051,.035,.041,i%4===0?C.furDark:C.fur)}
 seg(upper,[.09,1.02,.28],[.15,.26,.34],.012,C.fold,.010);seg(upper,[.15,1.02,.30],[.20,.31,.34],.009,"b9a185");
 for(let side of [-1,1]){
  let i=side===-1?0:1,phase=legs[i],foot=P.feet?P.feet[i]:[side*.18,.09,Math.sin(phase)*.17],k=[side*.16,.32,foot[2]*.5];seg(r,[side*.16,.43,0],k,.105,C.robe);seg(r,k,foot,.092,C.skinDark);
  let fm=compose(r,T(...foot),X(P.footTilt?P.footTilt[i]:0));ball(fm,0,0,.075,.127,.075,.19,C.skinDark);for(let j=-1;j<=1;j++){ball(fm,j*.065,-.005,.21,.045,.045,.077,C.skin);ball(fm,j*.065,-.007,.27,.027,.025,.034,C.nail)}
  let shoulder=[side*.30,1.00,0],angle=arms[i],elbow=[side*.30+side*.18*Math.cos(angle),.81+.20*Math.sin(Math.abs(angle)),.04+.04*Math.sin(angle)],hand=[side*.40+side*.19*Math.sin(Math.abs(angle)),.63+.33*Math.sin(Math.abs(angle)),.11];
  if(P.hands){hand=P.hands[i];elbow=[mix(shoulder[0],hand[0],.45)+side*.10,mix(shoulder[1],hand[1],.52)-.08,mix(shoulder[2],hand[2],.45)-.04]}
  seg(upper,shoulder,elbow,.162,C.robe);seg(upper,elbow,hand,.151,C.robe);ball(upper,...elbow,.153,.152,.149,C.robe);ball(upper,...hand,.145,.105,.139,C.furDark);
  let palm=[hand[0],hand[1]-.035,hand[2]+.08];ball(upper,...palm,.115,.085,.100,C.skin);
  for(let j=-1;j<=1;j++){let f=[palm[0]+j*.06,palm[1]-.078,palm[2]+.052];ball(upper,...f,.043,.072,.047,C.skin,0,0,j*.13);ball(upper,f[0],f[1]-.043,f[2]+.023,.027,.024,.028,C.nail)}
 }
 // Broad, slightly flattened cranium; layered cheeks, jaw, sculpted nose and forehead.
 ball(h,0,.025,0,.671,.504,.518,C.skin);ball(h,0,-.13,.037,.55,.357,.452,C.skin);
 for(let side of [-1,1]){
  let earM=compose(h,T(side*.49,.035,-.035),Z(side*(.045+antenna*.32+(P.earTilt?P.earTilt[side<0?0:1]:0))),S(side,1,1));
  shape(earM,"ear",0,0,0,1.04,1,.96,C.skin);
  shape(earM,"ear",.070,.006,.108,.86,.73,.38,C.ear);
  ball(h,side*.54,.018,.06,.13,.16,.17,C.skin);
  ball(h,side*.31,-.17,.29,.24,.17,.159,C.skin);
  let close=side<0?blink:Math.max(blink,wink),ey=Math.max(.013,.205*(1-close)),em=compose(h,T(side*.285,.025,.397),Y(side*.23),Z(side*-.11));
  ball(em,0,0,0,.242,.222,.105,close>.8?C.skin:C.skinDark);if(close<.91)ball(em,0,.018,.025,.222,ey,.103,C.eye);
  if(close<.86){let gaze=P.gaze||[0,0],eg=compose(em,T(gaze[0]*.034,gaze[1]*.027,0));ball(eg,0,.008,.116,.15,Math.max(.009,ey*.75),.021,"362c20");ball(eg,0,.018,.134,.098,Math.max(.005,ey*.61),.016,"181817");ball(eg,-.066,.072* (1-close),.150,.032,.037*(1-close)+.006,.010,"f0f2e8");ball(eg,.062,-.04*(1-close),.141,.015,.016,.009,"91a59f")}
  let lidY=.02+ey;if(close<.8)ball(em,0,lidY,.014,.224,.019,.096,C.skin);
  if(close>.8)ball(em,0,-.015,.107,.185,.014,.015,"53644a");
  brow(h,side,P.brow||0)
 }
 ball(h,0,-.091,.488,.096,.052,.071,C.skinLight);ball(h,-.047,-.118,.543,.017,.013,.013,C.skinDark);ball(h,.047,-.118,.543,.017,.013,.013,C.skinDark);
 let mouth=(smile>.3?.018+.016*smile:.012)+(P.jaw||0)*.037;ball(h,0,-.232,.461,.112,mouth,.025,"44563d");ball(h,0,-.267-(P.jaw||0)*.022,.445,.119,.023,.030,C.skin);
 if(smile>.4){ball(h,-.115,-.217,.47,.035,.018,.018,C.skinDark);ball(h,.115,-.217,.47,.035,.018,.018,C.skinDark)}
 // Shallow forehead folds and sparse short fuzz near crown.
 for(let j=0;j<3;j++)ball(h,0,.285+j*.059,.375-j*.055,.24-j*.034,.010,.013,j%2?C.skinLight:"85916f");
 for(let i=0;i<12;i++){let v=(i-5.5)/5.5;seg(h,[v*.37,.475-.08*v*v,-.03+Math.sin(i)*.045],[v*.40,.513-.09*v*v,-.065+Math.cos(i)*.04],.008,"c5c6a0")}
 let grip=P.hands?P.hands[1]:[.43,.73,.25],k=compose(upper,T(grip[0],grip[1]+.012,grip[2]+.19),X(prop==="cup"?-.91*propAmount:0),Z(-.12));
 if(prop==="cookie"){shape(k,P.bite?"cookieBite":"cookieFull",0,0,0,.163,.163,.037,"b79461");for(let j=0;j<7;j++){let a=j*TAU/7;if(P.bite&&Math.abs(Math.atan2(Math.sin(a-.78),Math.cos(a-.78)))<.80)continue;ball(k,.105*Math.cos(a),.105*Math.sin(a),.039,.022,.020,.012,"564030")}}
 if(prop==="cup"){let level=P.waterLevel??1;ball(k,0,.028,0,.13,.17,.115,"a5b5b3");ball(k,0,-.042+.075*level,.045,.104,.135*level+.015,.082,"638d99");ring(k,0,.178,0,.126,.065,.118,"c9dbd7");ball(k,0,.015+.145*level,.010,.100,.012,.094,"7bbdd0")}

}
function poseAt(id,t,edge,variant={route:"left",seed:0,height:4.4}){
 let p={x:0,y:0,z:0,turn:0,lean:0,head:0,blink:0,wink:0,arms:[0,0],legs:[0,0],seated:false,sleep:false,smile:.25,antenna:.03*Math.sin(t*TAU),squash:0,prop:null,propAmount:0,nod:0,brow:0},q=null,fx=[],s=Math.sin(t*TAU);
 let blinkAt=(at,w=.035)=>ease(1-Math.abs(t-at)/w),phase=(a,b)=>ease((t-a)/(b-a)),window=(a,b,c,d)=>phase(a,b)*(1-phase(c,d)),rest=[[-.43,.68,.12],[.43,.68,.12]],hands=(a,b,v)=>a.map((x,i)=>mix(x,b[i],v));
 let sec=t*motions[id][1],seed=variant.seed||0;p.blink=Math.max(blinkAt(.24+rand(seed+23)*.2,.065/motions[id][1]+.02),blinkAt(.68+rand(seed+51)*.16,.06/motions[id][1]+.02));p.breath=Math.sin(sec*TAU*.38);p.earTilt=[.018*Math.sin(sec*3.1+seed),.019*Math.sin(sec*2.6+seed*.5+.7)];p.look=.025*Math.sin(sec*1.5+seed);p.hands=rest;p.bodyPitch=0;p.jaw=0;p.seatBlend=0;p.bite=false;p.waterLevel=1;p.feet=[[-.18,.09,0],[.18,.09,0]];p.footTilt=[0,0];
 switch(id){
 case 0:{let v=1-phase(0,.78),sign=variant.route==="right"?1:-1;p.x=variant.route==="top"?.24*Math.sin(t*Math.PI)*v:sign*(edge+1.9)*v;p.y=.68+.07*Math.sin(t*TAU)+(variant.route==="top"?v*variant.height:.12*Math.sin(t*Math.PI)*v);p.turn=-sign*.22*v;p.lean=sign*.07*v;p.seated=true;p.seatBlend=1;q=[p.x,p.y-.45,0,p.lean];p.smile=.55;break}
 case 1:{let w=window(.08,.31,.69,.94);p.y=.28+1.23*w+.06*s*w;p.hands=[hands(rest[0],[-.74,1.13,.42],w),hands(rest[1],[.74,1.13,.42],w)];p.blink=w;p.antenna=-.17*w;p.nod=-.09*w;p.brow=.035*w;q=[0,.04,0,0];for(let i=0;i<5;i++){let a=t*TAU*.8+i*TAU/5;fx.push(["rock",Math.cos(a)*1.42,.23+(1.0+.33*Math.sin(a*2))*w,.60*Math.sin(a),a])}break}
 case 2:{let land=phase(.04,.78);p.y=mix(Math.max(4.7,variant.height+.6),.68,land);p.hands=[[-.63,1.1,.25],[.63,1.1,.25]].map((h,i)=>hands(h,rest[i],phase(.68,1)));p.blink=.35*window(0,.1,.55,.78);p.seatBlend=phase(.72,.92);p.seated=p.seatBlend>.5;p.squash=.22*pulse(t,.76,.97);q=[0,.17,0,0];break}
 case 3:{let v=window(.04,.31,.66,.98);p.x=edge+1.5-1.50*v;p.turn=-.45*v;p.lean=.15*v;p.head=.26*v;p.brow=.05*v;p.hands=[hands(rest[0],[-.50,1.12,.45],v),hands(rest[1],[.46,1.11,.24],v)];p.blink=blinkAt(.58);p.smile=.4;break}
 case 4:{let distance=edge*1.04,travel=t<.12?.5*t*t/.12:t>.88?.88-(1-t)*(1-t)/.24:t-.06;travel=clamp(travel/.88);let cycles=Math.max(3,Math.ceil(distance/.91)),f=travel*cycles,turn=1.08,step=distance/cycles/Math.sin(turn),amp=window(0,.10,.90,1);p.x=mix(-edge*.52,edge*.52,travel);p.turn=turn;p.bodyPitch=.07*amp;p.y=.03+.026*(1-Math.cos(f*TAU*2))*amp;p.nod=.021*Math.cos(f*TAU*2)*amp;p.head=.038*Math.sin(f*TAU)*amp;for(let i=0;i<2;i++){let u=(f+i*.5)%1,stance=u<.52,rel=stance?mix(step*.26,-step*.26,u/.52):mix(-step*.26,step*.26,ease((u-.52)/.48)),lift=stance?0:.15*Math.sin(Math.PI*(u-.52)/.48);p.feet[i]=[(i?1:-1)*.19,.09+lift*amp-(p.y-.03),rel*amp];p.footTilt[i]=stance?.10*(u/.52-.5)*amp:.32*Math.sin(Math.PI*(u-.52)/.48)*amp;p.hands[i]=[(i?1:-1)*.45,.68+.025*Math.sin(u*TAU),.13-rel*.64*amp]}p.earTilt=[.055*Math.sin(f*TAU-.7),.055*Math.sin(f*TAU+.4)];p.smile=.40;break}
 case 5:{let u=clamp((t-.22)/.53),flight=4*u*(1-u),prep=window(.025,.18,.21,.285),land=window(.75,.81,.85,.98);p.x=mix(-Math.min(edge*.47,2),Math.min(edge*.47,2),u);p.y=1.55*flight;p.squash=.75*prep+.83*land;p.bodyPitch=.18*prep-.13*flight+.18*land;p.lean=-.07*flight;p.nod=.16*prep+.12*land;p.turn=.84;p.hands=[hands(rest[0],[-.68,1.25,.32],flight),hands(rest[1],[.68,1.25,.32],flight)];p.hands=p.hands.map((h,i)=>hands(h,[(i?1:-1)*.55,.76,.40],land));p.feet=[[-.18,.09+.15*flight,.08+.12*flight],[.18,.09+.27*flight,-.17*flight]];p.footTilt=[-.24*flight,.27*flight];p.smile=.25+.6*flight;p.antenna=-.25*flight+.14*land;for(let i=0;i<8;i++){if(t>.75&&t<.91){let l=(t-.75)/.16,a=i*TAU/8;fx.push(["dust",p.x+Math.cos(a)*l*.56,.03+.14*Math.sin(l*Math.PI),Math.sin(a)*l*.43,a,1-l])}}break}
 case 6:p.y=.72+.14*s;p.blink=1;p.seated=true;p.seatBlend=1;p.hands=[[-.40,.72,.41],[.40,.72,.41]];p.feet=[[-.12,.18,.22],[.12,.18,.25]];p.nod=.05;q=[0,.05,0,0];for(let i=0;i<2;i++)fx.push(["ring",0,p.y+.39+i*.31,0,t*TAU]);break;
 case 7:{let w=window(.09,.3,.67,.94);p.head=.22*w;p.turn=-.29*w;p.wink=Math.max(blinkAt(.47,.10),0);p.brow=.06*w;p.antenna=.29*w;p.smile=.92*w+.20;p.hands=[rest[0],hands(rest[1],[.28,1.26,.40],w)];break}
 case 8:{let lift=window(.12,.37,.46,.58),hold=window(.56,.72,.87,.97),bite=window(.31,.40,.44,.52),chew=window(.44,.52,.76,.90);p.hands=[hands(rest[0],[-.18,.83,.33],lift*.7),hands(rest[1],[.10,1.22,.44],lift)];p.hands[1]=hands(p.hands[1],[.31,.81,.46],hold);p.prop="cookie";p.propAmount=lift;p.bite=t>.44;p.nod=.18*lift+.025*Math.sin(sec*TAU*2.1)*chew;p.head=.055*lift;p.jaw=.95*bite+chew*(.28+.28*Math.sin(sec*TAU*2.5));p.smile=.36+.45*phase(.5,.85);p.blink=Math.max(p.blink,.75*blinkAt(.48,.04));if(t>.44&&t<.65){let l=(t-.44)/.21;for(let i=0;i<6;i++)fx.push(["crumb",p.hands[1][0]+(rand(i+seed)-.5)*.22*l,1.43-.52*l*l,.64+rand(i+seed+9)*.12,i+6*l,1-l])}break}
 case 9:{let lift=window(.08,.36,.68,.92),sip=window(.36,.47,.62,.72),swallow=window(.64,.70,.77,.85);p.hands=[hands(rest[0],[-.18,.91,.45],lift),hands(rest[1],[.10,1.20,.43],lift)];p.prop="cup";p.propAmount=sip;p.waterLevel=1-.63*phase(.47,.66);p.nod=-.16*sip+.065*swallow;p.blink=Math.max(p.blink,.70*sip);p.smile=.20+.52*phase(.76,.94);p.jaw=.18*swallow;break}
 case 10:{let settle=phase(.02,.34);p.y=mix(.67,.45,settle)+.027*Math.sin(t*TAU*2);p.x=mix(.05,-.78,settle);p.seated=true;p.seatBlend=1;p.sleep=true;p.blink=settle;p.smile=0;p.lean=-1.34*settle;p.head=.22*settle;p.nod=.16*settle;p.hands=[[-.33,.72,.22],[.33,.72,.22]];q=[0,.08,0,0];for(let i=0;i<3;i++)fx.push(["zzz",.77+i*.28,1.1+i*.27+((t+i*.2)%1)*.24,.3,i]);break}
 case 11:{let w=window(.03,.16,.83,.99),a=Math.abs(Math.sin(t*TAU*3));p.y=.42*a*w;p.squash=.25*(1-a)*w;p.turn=.18*Math.sin(t*TAU*2);p.hands=[hands(rest[0],[-.68,1.52,.16],w),hands(rest[1],[.68,1.52,.16],w)];p.head=.09*Math.sin(t*TAU*3);p.smile=.97;p.jaw=.32*w;p.antenna=.23*w;for(let burst=0;burst<3;burst++){let age=sec-(.25+burst*1.45);if(age<0||age>3.1)continue;for(let i=0;i<30;i++){let n=seed*101+burst*83+i,life=2.2+.9*rand(n+5);if(age>life)continue;let k=age/life,x=mix(-edge*.92,edge*.92,rand(n+9))+(rand(n+11)-.5)*edge*.38*age,y=(variant.height||4.4)*.78+(.45+rand(n+15))*age-1.0*age*age;fx.push([i%9===0?"star":"confetti",x,y,.22+rand(n+17)*.8,n+age*4,1-ease((k-.78)/.22)])}}break}
 case 12:{let v=phase(.32,1),sign=variant.route==="left"?-1:1;p.seatBlend=phase(.04,.28);p.seated=p.seatBlend>.5;p.x=variant.route==="top"?0:sign*(edge+1.9)*v;p.y=mix(0,.69,p.seatBlend)+.036*s+(variant.route==="top"?v*variant.height:0);p.turn=sign*.22*v;q=[p.x,p.y-.45,0,-sign*.07*v];break}

 }return {p,q,fx}
}
function rand(i){return ((Math.sin(i*127.1+311.7)*43758.5453)%1+1)%1}
function effects(list){for(let [kind,x,y,z,a,alpha=1] of list){if(alpha<=.01)continue;let m=T(x,y,z);if(kind==="dust")ball(m,0,0,0,.055,.027,.05,"d4c2a0",0,0,0,0,alpha*.55);else if(kind==="crumb")block(m,0,0,0,.023,.019,.016,"c29a65",a,a*.7,a*.9,0,alpha);else if(kind==="rock")block(m,0,0,0,.10,.12,.08,"929ab3",a,a*.7,a*.2);else if(kind==="ring")ring(m,0,0,0,1.03,.035,.85,"66dbea",0,a,0,.5);else if(kind==="confetti")block(m,0,0,0,.034,.085,.014,["f6bb65","78ead9","d69dff","ff83a8","96b4ff"][Math.floor(rand(a|0)*5)],a,a*.7,a*.9,.15,alpha);else if(kind==="star"){for(let j=0;j<5;j++)ball(compose(m,Z(a+j*TAU/5)),0,.063,0,.035,.09,.03,"ffe080",0,0,0,.45)}else if(kind==="zzz"){for(let j=0;j<3;j++)ball(m,j*.044,j===1?-.018:.018,0,.026,.026,.02,"b0dcff",0,0,0,.45)}}}
// Keep the same rig and motion on systems without a working GPU.
try{if(!init())gl=null}catch(e){gl=null;canvas=document.createElement("canvas")}
if(!gl){ctx=canvas.getContext("2d",{alpha:true});if(!ctx)throw Error("Character rendering unavailable")}
const cpuShapes=[];
const cpuMeshes={torus,cube,ear,robe,collar,shell,cookieFull,cookieBite};
function project(m,x,y,z){
 const w=width/2,h=height/2;
 return [w*(1+m[0]*x+m[4]*y+m[8]*z+m[12]),h*(1-m[1]*x-m[5]*y-m[9]*z-m[13]),m[2]*x+m[6]*y+m[10]*z+m[14]]
}
function shade(c,f){return "rgb("+c.map(v=>Math.round(Math.max(0,Math.min(1,v*f))*255)).join(",")+")"}
function cpuDraw(){
 const queue=[];
 for(const o of cpuShapes){
  const m=mul(vp,o.m),center=project(m,0,0,0);
  if(o.kind==="sphere"){
   const xs=[m[0],m[4],m[8]].map(v=>v*width/2),ys=[m[1],m[5],m[9]].map(v=>-v*height/2);
   const xx=xs.reduce((n,v)=>n+v*v,0),yy=ys.reduce((n,v)=>n+v*v,0),xy=xs.reduce((n,v,i)=>n+v*ys[i],0),d=Math.hypot(xx-yy,2*xy);
   const rx=Math.sqrt(Math.max(.03,(xx+yy+d)/2)),ry=Math.sqrt(Math.max(.03,(xx+yy-d)/2)),theta=.5*Math.atan2(2*xy,xx-yy);
   if(center[0]+rx<0||center[0]-rx>width||center[1]+rx<0||center[1]-rx>height)continue;
   queue.push({z:center[2],draw(){ctx.save();ctx.globalAlpha=o.a;ctx.translate(center[0],center[1]);ctx.rotate(theta);ctx.scale(rx,ry);
    const gr=ctx.createRadialGradient(-.35,-.4,.04,0,0,1.05);gr.addColorStop(0,shade(o.c,1.22+o.g));gr.addColorStop(.55,shade(o.c,1.02+o.g));gr.addColorStop(1,shade(o.c,.64+o.g));ctx.fillStyle=gr;ctx.beginPath();ctx.arc(0,0,1,0,TAU);ctx.fill();ctx.restore()}})
  }else{
   const arr=cpuMeshes[o.kind];
   for(let i=0;i<arr.length;i+=18){
    const a=project(m,arr[i],arr[i+1],arr[i+2]),b=project(m,arr[i+6],arr[i+7],arr[i+8]),c=project(m,arr[i+12],arr[i+13],arr[i+14]);
    const cross=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
    if(Math.abs(cross)<.08||Math.max(a[0],b[0],c[0])<0||Math.min(a[0],b[0],c[0])>width||Math.max(a[1],b[1],c[1])<0||Math.min(a[1],b[1],c[1])>height)continue;
    const n=[arr[i+3],arr[i+4],arr[i+5]],world=[o.m[0]*n[0]+o.m[4]*n[1]+o.m[8]*n[2],o.m[1]*n[0]+o.m[5]*n[1]+o.m[9]*n[2],o.m[2]*n[0]+o.m[6]*n[1]+o.m[10]*n[2]],len=Math.hypot(...world)||1;
    if(world[2]<-.06*len&&o.kind!=="cookieFull"&&o.kind!=="cookieBite")continue;
    const light=.62+.48*Math.max(0,(-.4*world[0]+.6*world[1]+.7*world[2])/len)+o.g,col=shade(o.c,light);
    queue.push({z:(a[2]+b[2]+c[2])/3,draw(){ctx.globalAlpha=o.a;ctx.fillStyle=col;ctx.strokeStyle=col;ctx.lineWidth=.55;ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.lineTo(c[0],c[1]);ctx.closePath();ctx.fill();if(o.a===1)ctx.stroke()}})
   }
  }
 }
 queue.sort((a,b)=>b.z-a.z);for(const o of queue)o.draw();ctx.globalAlpha=1;
}
canvas.id="grogu-desktop-canvas";
Object.assign(canvas.style,{position:"fixed",inset:"0",zIndex:"100",pointerEvents:"none",visibility:"hidden",background:"transparent"});
document.body.appendChild(canvas);
let mode="ready",event="",title="",line="",scene="",speed=1,age=0,clock=0,last=0,raf=0,lastDraw=0;
let route="left",previousRoute="",seed=0,clip=7,action="",previous=null,current=null,pointerX=.5,pointerY=.8,gaze=0,gazeY=0;
let root={x:.5,y:.82},width=0,height=0;
const eventTitles={water:"Water reminder",movement:"Walking / stretching reminder",morning:"Morning task planning",evening:"Evening task review",entertainment:"Just for fun"};
const picks={water:[9],movement:[4,5],morning:[7,1],evening:[6,10],entertainment:[1,7,8,11]};
let entranceClip=0,preview=null,reactionLength=2.5,previousClip={};
function pick(a){return a[Math.floor(Math.random()*a.length)]}
function nextRoute(){const result=pick(["left","right","top"].filter(x=>x!==previousRoute));previousRoute=result;return result}
function phase(next){previous=current;mode=next;age=0}
function interpolate(a,b,k){if(typeof a==="number"&&typeof b==="number")return mix(a,b,k);if(Array.isArray(a)&&Array.isArray(b)&&a.length===b.length)return a.map((v,i)=>interpolate(v,b[i],k));return k<.5?a:b}
function transition(a,b,k){
 if(!a||k>=1)return b;
 let p={};for(let key of Object.keys(b.p))p[key]=interpolate(a.p[key],b.p[key],k);
 return {p,q:a.q&&b.q?interpolate(a.q,b.q,k):k<.5?a.q:b.q,fx:b.fx};
}
function stop(){if(raf)cancelAnimationFrame(raf);raf=0;mode="ready";canvas.style.visibility="hidden";last=0;current=null;previous=null;return true}
function drawDesktop(){
 const dpr=Math.min(devicePixelRatio||1,1),w=Math.max(1,Math.round(canvas.clientWidth*dpr)),h=Math.max(1,Math.round(canvas.clientHeight*dpr));
 if(w!==width||h!==height){canvas.width=width=w;canvas.height=height=h}
 if(gl){gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT)}else {ctx.clearRect(0,0,w,h);cpuShapes.length=0}
 const vh=Math.max(4.6,canvas.clientHeight/104),vw=vh*w/h,vc=vh/2-.25,edge=vw/2;
 const eye=[0,vc+.28,9];vp=mul(ortho(vw,vh),lookAt(eye,[0,vc,0]));if(gl){gl.uniformMatrix4fv(loc.vp,false,vp);gl.uniform3fv(loc.eye,eye)}
 const v={route,seed,height:vh+1.2};
 let target;
 if(mode==="entrance")target=poseAt(entranceClip,clamp(age/3),edge,v);
 else if(mode==="exit")target=poseAt(12,clamp(age/3),edge,v);
 else if(mode==="reaction"){target=poseAt(action==="done"?11:action==="snooze"?7:7,clamp(age/reactionLength),edge,v);target.fx=[];}
 else {
   const dur=clip<0?0:motions[clip][1];
   if(age<dur){
     target=poseAt(clip,clamp(age/dur),Math.min(edge,3),v);
     if(clip===4||clip===5)target.p.x*=.6;if(clip===3)target.p.x=(target.p.x-(Math.min(edge,3)+1.5))*.45;
   } else {
     target=poseAt(7,0,edge,v);target.p.breath=Math.sin(clock*2.3);target.p.blink=ease(1-Math.abs(clock%4.7-.15)/.15);
     target.p.earTilt=[.035*Math.sin(clock*2),.035*Math.sin(clock*2+.7)];
     if(clip>=0&&age>dur&&age<dur+.5){let end=poseAt(clip,1,Math.min(edge,3),v);if(clip===4||clip===5)end.p.x*=.6;if(clip===3)end.p.x=(end.p.x-(Math.min(edge,3)+1.5))*.45;target=transition(end,target,ease((age-dur)/.5));}
   }
   const dx=pointerX-(.5+target.p.x/vw),dy=pointerY-(1-(target.p.y+1.6+.25)/vh);
   gaze=mix(gaze,Math.max(-.38,Math.min(.38,dx*1.2)),.12);
   gazeY=mix(gazeY,Math.max(-.13,Math.min(.13,dy*.45)),.12);
   if(!target.p.sleep&&(clip!==6||age>dur)){target.p.look+=gaze;target.p.nod+=gazeY;target.p.head+=gaze*.13;target.p.gaze=[gaze*2.3,-gazeY*4];
   if(Math.abs(dx)<.12&&Math.abs(dy)<.18){target.p.earTilt=target.p.earTilt.map((v,i)=>v+.045*Math.sin(clock*5+i));}}
 }
 if(mode!=="entrance"&&previous&&age<.55)target=transition(previous,target,ease(age/.55));
 current=target;root={x:clamp(.5+target.p.x/vw),y:clamp(1-(target.p.y+1.15+.25)/vh),radius:Math.min(.23,1.7/vw)};
 if(target.q)podAt(...target.q);alien(target.p);effects(target.fx);if(!gl)cpuDraw();
}
function tick(ms){
 if(mode==="ready")return;
 const dt=last?Math.min(.25,(ms-last)/1000):0;last=ms;clock+=dt;age+=dt*speed;
 if(mode==="entrance"&&age>=3)phase("talk");
 else if(mode==="reaction"&&age>=reactionLength){route=nextRoute();phase("exit")}
 else if(mode==="exit"&&age>=3){stop();return}
 if(ms-lastDraw>=(gl?33:55)){lastDraw=ms;try{drawDesktop()}catch(e){console.error("Character frame failed",e);stop();return}}
 raf=requestAnimationFrame(tick);
}
canvas.addEventListener("webglcontextlost",e=>{e.preventDefault();stop()});
return {
 start(o){if(mode!=="ready"||!Object.hasOwn(eventTitles,o.event)||![.5,1,2].includes(Number(o.speed))||!o.joke_text)return false;
 event=o.event;title=eventTitles[event];line=String(o.joke_text);speed=Number(o.speed);route=nextRoute();seed++;preview=Number.isInteger(o.grogu_preview)&&o.grogu_preview>=0&&o.grogu_preview<13?o.grogu_preview:null;
 const pool=picks[event].filter(i=>i!==previousClip[event]);clip=preview===null?pick(pool.length?pool:picks[event]):preview;previousClip[event]=clip;
 entranceClip=preview===2||preview===null&&route==="top"?2:0;scene=motions[clip][0];if(clip===0||clip===2||clip===12)clip=-1;age=clock=last=lastDraw=0;previous=current=null;root={x:.5,y:.82};canvas.style.visibility="visible";mode="entrance";raf=requestAnimationFrame(tick);return true},
 respond(a,id,text){if(mode!=="talk"||!["done","snooze","dismiss"].includes(a))return false;action=a;line=String(text||"");title=a==="done"?"Nice work":a==="snooze"?"See you shortly":"See you";phase("reaction");return true},
 stop,pointer(x,y){pointerX=clamp(x);pointerY=clamp(y)},
 snapshot(){return {mode,event,title,line,scene,dialog:mode==="talk"||mode==="reaction"&&!!line,root,backend:gl?"Baby Yoda / WebGL":"Baby Yoda / CPU 3D",raf:!!raf,skills:motions.map(m=>m[0])}}
};
}
window.dexDesktop={
 start(o){
   if((active==="grogu"&&grogu?grogu.snapshot():spider.snapshot()).mode!=="ready")return false;
   if(o.character==="grogu"){
     try{spider.stop();if(!grogu)grogu=createGrogu();active="grogu";return grogu.start(o)}
     catch(e){console.error("Baby Yoda renderer unavailable",e);if(grogu)grogu.stop();active="spider"}
   }
   active="spider";return spider.start(o)
 },
 respond(a,id,text){return active==="grogu"?grogu.respond(a,id,text):spider.respond(a,id)},
 stop(){if(grogu)grogu.stop();active="spider";return spider.stop()},
 pointer(x,y){if(active==="grogu"&&grogu)grogu.pointer(x,y)},
 snapshot(){return active==="grogu"?grogu.snapshot():spider.snapshot()}
};
})();
// GROGU_INTEGRATION_END
