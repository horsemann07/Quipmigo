// DUO_INTEGRATION_BEGIN
(function(){
'use strict';
const existing=window.dexDesktop;
let duo=null,selected=false;
function makeDuo(){
const canvas=document.createElement('canvas'),c=canvas.getContext('2d'),W=1100,H=540,G=445;
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),mix=(a,b,t)=>a+(b-a)*t,smooth=t=>{t=clamp(t);return t*t*(3-2*t)},ramp=(t,a,b)=>clamp((t-a)/(b-a)),ease=(t,a,b)=>smooth(ramp(t,a,b)),pulse=(t,a,b)=>Math.sin(Math.PI*ramp(t,a,b))*(t>=a&&t<=b?1:0);
const path=(fill,stroke,width,draw)=>{c.beginPath();draw();if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=width;c.lineJoin='round';c.lineCap='round';c.stroke()}};
const ellipse=(x,y,rx,ry,fill,stroke=null,w=2.1,rot=0)=>path(fill,stroke,w,()=>c.ellipse(x,y,rx,ry,rot,0,Math.PI*2));
const line=(x,y,x2,y2,col,w=2)=>path(null,col,w,()=>{c.moveTo(x,y);c.lineTo(x2,y2)});
const outline='#29303a',blue='#6f8ca8',blueDark='#526f8b',white='#f4f0db',brown='#b97740',brownDark='#8e552a',tan='#e8b979';
const POS={
 idle:{arm:[[-38,-91],[38,-91]],leg:[[-20,-4],[20,-4]],tilt:0,head:0,sq:0},
 carry:{arm:[[-18,-115],[28,-117]],leg:[[-20,-4],[20,-4]],tilt:0,head:0,sq:0},
 sneak:{arm:[[-16,-127],[42,-119]],leg:[[-20,-4],[20,-4]],tilt:.14,head:.04,sq:.06},
 reach:{arm:[[-20,-112],[76,-117]],leg:[[-23,-4],[20,-4]],tilt:.14,head:.10,sq:0},
 grab:{arm:[[-12,-117],[52,-126]],leg:[[-20,-4],[20,-4]],tilt:.04,head:0,sq:0},
 angry:{arm:[[-30,-121],[40,-128]],leg:[[-26,-4],[25,-4]],tilt:.13,head:.06,sq:.06},
 shock:{arm:[[-65,-161],[56,-170]],leg:[[-28,-4],[26,-4]],tilt:-.13,head:-.10,sq:-.10},
 skid:{arm:[[-57,-113],[53,-128]],leg:[[20,-5],[46,-7]],tilt:-.40,head:-.09,sq:.12},
 laugh:{arm:[[-14,-112],[36,-108]],leg:[[-23,-4],[22,-4]],tilt:-.12,head:-.14,sq:.05},
 run:{arm:[[-35,-105],[35,-112]],leg:[[-20,-4],[20,-4]],tilt:.19,head:.03,sq:0},
 sleep:{arm:[[-18,-73],[31,-75]],leg:[[-16,-4],[20,-4]],tilt:-.45,head:.20,sq:.43},
 sit:{arm:[[-21,-77],[33,-77]],leg:[[-24,-4],[29,-4]],tilt:0,head:.06,sq:.42},
 wave:{arm:[[-30,-90],[62,-166]],leg:[[-21,-4],[21,-4]],tilt:0,head:-.04,sq:0},
 wet:{arm:[[-48,-108],[47,-111]],leg:[[-23,-4],[23,-4]],tilt:0,head:.10,sq:.08},
 drink:{arm:[[-18,-112],[31,-148]],leg:[[-20,-4],[20,-4]],tilt:-.07,head:-.10,sq:0}
};
function pose(x,y,face,mode,mood='normal',visible=true){return{x,y,face,mode,mood,visible}}
function S(time,frames){let n=frames.length-1;if(time<=frames[0][0])return frames[0][1];if(time>=frames[n][0])return frames[n][1];for(let i=0;i<n;i++){let[a,pa]=frames[i],[b,pb]=frames[i+1];if(time>=a&&time<b){let u=ramp(time,a,b),k=pa.mode==='run'||pb.mode==='run'?u:smooth(u);if((pa.x>W+20&&pb.x<-20)||(pa.x<-20&&pb.x>W+20))return u<.99?pa:pb;let p={...pa,x:mix(pa.x,pb.x,k),y:mix(pa.y,pb.y,k),mode:u>.48?pb.mode:pa.mode,mood:u>.52?pb.mood:pa.mood,face:u>.5?pb.face:pa.face,visible:pa.visible||pb.visible};p.velocity=(pb.x-pa.x)/(b-a)*(pa.mode==='run'||pb.mode==='run'?1:6*u*(1-u));p.blend=[pa.mode,pb.mode,smooth(u)];return p}}}
function model(p,mouse,t){
 let a=POS[p.mode]||POS.idle;if(p.blend){const [i,j,k]=p.blend,aa=POS[i],bb=POS[j];a={arm:aa.arm.map((v,n)=>v.map((z,m)=>mix(z,bb.arm[n][m],k))),leg:aa.leg.map((v,n)=>v.map((z,m)=>mix(z,bb.leg[n][m],k))),tilt:mix(aa.tilt,bb.tilt,k),head:mix(aa.head,bb.head,k),sq:mix(aa.sq,bb.sq,k)}}
 a={...a,arm:a.arm.map(v=>[...v]),leg:a.leg.map(v=>[...v])};let bob=0,scale=mouse?.54:1;
 if(p.mode==='run'||p.mode==='sneak'||(Math.abs(p.velocity||0)>22&&['carry','idle','drink','grab'].includes(p.mode))){let fast=p.mode==='run'||Math.abs(p.velocity||0)>210,amp=clamp(Math.abs(p.velocity||0)/160,.25,1),f=t*(fast?19:9),l=(fast?45:23)*amp;for(let i=0;i<2;i++){let z=f+i*Math.PI;a.leg[i]=[Math.cos(z)*l, -Math.max(0,Math.sin(z))*22*amp];if(p.mode==='run')a.arm[i]=[Math.cos(z+Math.PI)*34,-106+Math.sin(z)*17]}bob=-Math.abs(Math.sin(f))*8*scale*amp}
 if(p.mode==='laugh'){bob=-Math.abs(Math.sin(t*13))*4;a.head+=.08*Math.sin(t*13)}
 if(p.mode==='wet'){a.head+=.08*Math.sin(t*29);a.arm=a.arm.map(([x,y])=>[x+2*Math.sin(t*28),y])}
 if(p.mode==='wave')a.arm[1][0]+=11*Math.sin(t*12);
 return {p,a,scale,bob}
}
function localToWorld(m,v){let {p,a,scale,bob}=m,x=v[0]*p.face*scale*(1+a.sq*.2),y=v[1]*scale*(1-a.sq*.5),rot=a.tilt*p.face;return [p.x+x*Math.cos(rot)-y*Math.sin(rot),p.y+bob+x*Math.sin(rot)+y*Math.cos(rot)]}
function hand(m,which=1){return localToWorld(m,m.a.arm[which])}
function limb(from,to,fill,width,handColor,foot=false){
 let [x,y]=from,[xx,yy]=to;let kx=mix(x,xx,.5)+(foot?5:0),ky=mix(y,yy,.5)-3;
 path(null,outline,width+3,()=>{c.moveTo(x,y);c.quadraticCurveTo(kx,ky,xx,yy)});path(null,fill,width,()=>{c.moveTo(x,y);c.quadraticCurveTo(kx,ky,xx,yy)});
 if(foot){ellipse(xx+8,yy+1,17,8,handColor,outline,2)}
 else{ellipse(xx,yy,11,9,handColor,outline,2,-.15);for(let j=0;j<2;j++)line(xx-3+j*5,yy+2,xx-5+j*5,yy+6,outline,1)}
}
function tail(mouse,t){path(null,outline,mouse?6:12,()=>{c.moveTo(-16,-52);c.bezierCurveTo(-65,-45,-77,-79,-67,-96+8*Math.sin(t*5))});path(null,mouse?brown:blue,mouse?3.5:9,()=>{c.moveTo(-16,-52);c.bezierCurveTo(-65,-45,-77,-79,-67,-96+8*Math.sin(t*5))});if(!mouse)path(null,white,8,()=>{c.moveTo(-70,-87+7*Math.sin(t*5));c.lineTo(-67,-96+8*Math.sin(t*5))})}
function eye(x,y,rx,ry,mood,mouse,look){
 if(mood==='sleep'){path(null,outline,2.7,()=>{c.moveTo(x-rx,y);c.quadraticCurveTo(x,y+7,x+rx,y)});return}
 ellipse(x,y,rx,ry,mouse?'#fff7e2':'#f5e791',outline,1.8);
 if(!mouse)ellipse(x+look*3,y+1,rx*.48,ry*.63,'#5c874b',outline,1);
 ellipse(x+look*3,y+1,mouse?rx*.42:rx*.24,ry*.53,'#20232a');ellipse(x+look*3-2,y-4,2.4,3.3,'#fff');
 if(mood==='angry'){path(mouse?brown:blue,outline,1.5,()=>{c.moveTo(x-rx-2,y-ry-4);c.lineTo(x+rx+2,y-ry+6);c.lineTo(x+rx+2,y-ry-5);c.closePath()})}
}
function drawCharacter(m,mouse,t){
 let {p,a,scale,bob}=m;if(!p.visible||p.x<-150||p.x>W+150)return;
 const fur=mouse?brown:blue,light=mouse?tan:white,dark=mouse?brownDark:blueDark;
 if(p.y>G-2){ellipse(p.x,G+3,mouse?26:47,7,'#00000030')}
 c.save();c.translate(p.x,p.y+bob);c.rotate(a.tilt*p.face);c.scale(p.face*scale*(1+a.sq*.2),scale*(1-a.sq*.5));
 tail(mouse,t);
 limb([-12,-56],a.leg[0],fur,mouse?13:15,mouse?fur:white,true);
 limb([14,-56],a.leg[1],fur,mouse?13:15,mouse?fur:white,true);
 limb([-18,-118],a.arm[0],dark,13,mouse?fur:white);
 path(fur,outline,2.5,()=>{c.moveTo(-18,-130);c.bezierCurveTo(-43,-117,-36,-83,-36,-63);c.bezierCurveTo(-32,-36,28,-27,34,-60);c.bezierCurveTo(40,-92,32,-122,14,-132);c.closePath()});
 ellipse(5,-82,22,38,light,null,0,-.08);
 limb([18,-120],a.arm[1],fur,14,mouse?fur:white);
 c.save();c.translate(0,-154);c.rotate(a.head);
 if(mouse){
  ellipse(-29,-22,23,27,brown,outline,2.4,-.21);ellipse(-29,-22,16,20,'#e2a292',null,0,-.21);
  ellipse(28,-24,24,28,brown,outline,2.4,.18);ellipse(28,-24,17,21,'#e2a292',null,0,.18);
  path(brown,outline,2.4,()=>{c.moveTo(-31,-14);c.bezierCurveTo(-37,12,-24,35,0,35);c.bezierCurveTo(27,34,40,14,30,-13);c.bezierCurveTo(23,-37,-19,-39,-31,-14);c.closePath()});
  ellipse(9,17,26,18,tan);
  // small forelock
  path(brown,outline,1.7,()=>{c.moveTo(-7,-31);c.quadraticCurveTo(-5,-41,4,-36);c.quadraticCurveTo(4,-43,14,-35);c.lineTo(18,-31)});
 }else{
  // Tom's pointed ears, cheek tufts and swept crown.
  for(const d of [-1,1]){path(blue,outline,2.4,()=>{c.moveTo(d*14,-30);c.lineTo(d*43,-67);c.quadraticCurveTo(d*50,-42,d*42,-18);c.closePath()});path('#df9ca5',null,0,()=>{c.moveTo(d*23,-33);c.lineTo(d*40,-56);c.lineTo(d*39,-25);c.closePath()})}
  path(blue,outline,2.5,()=>{c.moveTo(-41,-16);c.quadraticCurveTo(-40,-34,-20,-37);c.lineTo(-12,-45);c.lineTo(-10,-36);c.lineTo(0,-45);c.lineTo(4,-36);c.lineTo(14,-43);c.lineTo(20,-34);c.quadraticCurveTo(43,-31,42,-11);c.lineTo(53,-6);c.lineTo(44,0);c.lineTo(54,7);c.lineTo(42,11);c.quadraticCurveTo(30,35,5,37);c.quadraticCurveTo(-27,36,-40,17);c.lineTo(-52,9);c.lineTo(-43,4);c.lineTo(-52,-3);c.lineTo(-41,-8);c.closePath()});
  ellipse(0,17,33,21,white);ellipse(-12,12,22,13,white);ellipse(14,12,22,13,white);
  for(let d of [-1,1])for(let j=0;j<3;j++)line(d*21,13+j*4,d*(55+j*2),7+j*10,outline,1.6);
 }
 let mood=p.mood,wide=mood==='shock',laugh=mood==='laugh'||mood==='happy',ey=mouse?9:13;
 eye(-12,-4,mouse?8:11,ey+(wide?5:0),mood,mouse,1);eye(12,-4,mouse?8:11,ey+(wide?5:0),mood,mouse,1);
 if(mood!=='sleep'){path(null,outline,2.5,()=>{c.moveTo(-21,-20);c.quadraticCurveTo(-13,-25,-5,-20);c.moveTo(5,-20);c.quadraticCurveTo(13,-25,21,-20)})}
 ellipse(3,10,mouse?7:10,4.5,'#24252b');ellipse(1,8,2.7,1.6,'#747378');
 if(laugh||wide){ellipse(4,27,wide?12:16,wide?13:8,'#522b2b',outline,1.7);ellipse(4,30,8,3.7,'#e28c91');if(laugh){path('#fff6e3',null,0,()=>{c.moveTo(-7,21);c.lineTo(14,21);c.lineTo(13,25);c.lineTo(-6,25);c.closePath()})}}
 else if(mood==='angry')path(null,outline,2.1,()=>{c.moveTo(-8,26);c.quadraticCurveTo(4,20,15,25)});
 else path(null,outline,2.0,()=>{c.moveTo(-8,22);c.quadraticCurveTo(2,29,15,21)});
 c.restore();c.restore();
}
function cup(x,y,angle=0,amount=.8){c.save();c.translate(x,y);c.rotate(angle);path('#cceeff55','#afe6fa',2.4,()=>{c.moveTo(-14,-34);c.lineTo(14,-34);c.lineTo(10,-2);c.quadraticCurveTo(0,2,-10,-2);c.closePath()});path('#4abfe7',null,0,()=>{let h=-4-27*amount;c.moveTo(-10,h);c.quadraticCurveTo(0,h+3,11,h);c.lineTo(8,-3);c.lineTo(-8,-3);c.closePath()});ellipse(0,-34,14,4,'#e5f8ff22','#d3f8ff',2);line(-9,-29,-6,-13,'#eafcff',2);c.restore()}
function balloon(x,y,scale=1){c.save();c.translate(x,y);c.scale(scale,scale);ellipse(0,-14,25,30,'#61bfe6',outline,2.2);ellipse(-8,-24,6,10,'#c9f4ff',null,0,-.45);path('#4c9ec8',outline,1.5,()=>{c.moveTo(0,16);c.lineTo(-6,23);c.lineTo(6,23);c.closePath()});c.restore()}
function alarm(x,y,shake=0){c.save();c.translate(x,y);c.rotate(shake);ellipse(0,-24,29,29,'#d9635c',outline,2.5);ellipse(0,-24,23,23,'#fff3d7',outline,1.6);for(let i=0;i<12;i++){let a=i*Math.PI/6;line(Math.sin(a)*18,-24+Math.cos(a)*18,Math.sin(a)*21,-24+Math.cos(a)*21,outline,1.1)}line(0,-24,10,-36,outline,3);line(0,-24,-9,-20,outline,2);ellipse(-21,-51,11,7,'#f4bd69',outline,2,-.4);ellipse(21,-51,11,7,'#f4bd69',outline,2,.4);line(-16,0,-23,8,outline,4);line(16,0,23,8,outline,4);c.restore()}
function pillow(x,y,rot=0){c.save();c.translate(x,y);c.rotate(rot);path('#ede4c2',outline,2.2,()=>{c.moveTo(-37,-17);c.quadraticCurveTo(0,-28,37,-17);c.quadraticCurveTo(30,0,37,17);c.quadraticCurveTo(0,28,-37,17);c.quadraticCurveTo(-30,0,-37,-17);c.closePath()});path(null,'#bfb394',1.5,()=>{c.moveTo(-26,-14);c.quadraticCurveTo(-12,-17,0,-14)});c.restore()}
function card(x,y){c.save();c.translate(x,y);path('#fcf0cf',outline,2.3,()=>{c.roundRect(-26,-46,53,58,4)});for(let i=0;i<3;i++){let yy=-34+i*15;line(-17,yy,-12,yy+4,'#448b69',2);line(-12,yy+4,-6,yy-4,'#448b69',2);line(1,yy,18,yy,'#8f846b',2)}c.restore()}
function particles(x,y,t,a,b,kind){let u=ramp(t,a,b);if(t<a||t>b)return;for(let i=0;i<14;i++){let ang=(i*2.39996),rad=(14+u*70)*(0.6+i%3*.24),xx=x+Math.cos(ang)*rad,yy=y+Math.sin(ang)*rad+u*u*35;c.globalAlpha=(1-u)*.85;if(kind==='water'){ellipse(xx,yy,3.6,7.2,'#7ed7f2',null,0,ang)}else ellipse(xx,yy,7+u*9,4+u*3,'#e2d9c9');c.globalAlpha=1}}
function star(x,y,t){c.save();c.translate(x,y);c.rotate(t*5);path('#ffd46d','#b58736',1.3,()=>{for(let j=0;j<10;j++){let a=j*Math.PI/5-Math.PI/2,r=j%2?4:9;j?c.lineTo(Math.cos(a)*r,Math.sin(a)*r):c.moveTo(Math.cos(a)*r,Math.sin(a)*r)}c.closePath()});c.restore()}
function waterDrops(x,y,t){for(let i=0;i<7;i++){let u=(t*.9+i*.17)%1;ellipse(x-26+i*8,y+u*38,2,5,'#7fd7f2')}}
function bottle(x,y,rot=0,fill=.9,capped=true){c.save();c.translate(x,y);c.rotate(rot);path('#c5eaf45e','#a7e1f2',2,()=>{c.roundRect(-19,-66,38,65,9);c.rect(-8,-80,16,14)});path('#49bee6',null,0,()=>c.roundRect(-15,-4-55*fill,30,Math.max(1,55*fill),4));path('#e2f1f6',outline,1,()=>c.roundRect(-19,-36,38,17,3));if(capped)path('#dd7656',outline,1.4,()=>c.roundRect(-10,-84,20,8,2));line(-12,-60,-12,-44,'#f1fcff',2);c.restore()}
function largeGlass(x,y,fill){c.save();c.translate(x,y);c.scale(1.8,2.15);cup(0,0,0,fill);c.restore()}
function iceCube(x,y,s,r=0){c.save();c.translate(x,y);c.rotate(r);path('#b3ecfa','#e2f8ff',1.5,()=>c.roundRect(-s/2,-s/2,s,s,4));line(-s*.3,-s*.28,s*.2,-s*.28,'#fff',1.4);line(-s*.3,-s*.28,-s*.3,s*.14,'#fff',1.3);c.restore()}
function paper(x,y,rot,w=48){c.save();c.translate(x,y);c.rotate(rot);path('#fff2d6','#665c50',1.5,()=>c.roundRect(-w/2,-9,w,18,2));for(let i=0;i<3;i++)line(-w*.35,-5+i*5,w*.3,-5+i*5,'#a19785',1);c.restore()}
function trophy(x,y,s=1){c.save();c.translate(x,y);c.scale(s,s);for(let d of [-1,1])path(null,'#e6ab49',5,()=>{c.moveTo(d*16,-43);c.bezierCurveTo(d*43,-48,d*42,-14,d*12,-21)});path('#f6c659',outline,1.7,()=>{c.moveTo(-20,-52);c.lineTo(20,-52);c.quadraticCurveTo(18,-22,6,-20);c.lineTo(6,-9);c.lineTo(19,-9);c.lineTo(19,0);c.lineTo(-19,0);c.lineTo(-19,-9);c.lineTo(-6,-9);c.lineTo(-6,-20);c.quadraticCurveTo(-18,-22,-20,-52);c.closePath()});star(0,-36,0);c.restore()}
function confetti(x,y,t,start,end){if(t<start||t>end)return;let u=ramp(t,start,end);for(let i=0;i<48;i++){let d=i*2.39996,dx=Math.cos(d)*(50+230*u)*(1+i%4*.16),dy=Math.sin(d)*105*u+190*u*u;c.save();c.globalAlpha=1-u;c.translate(x+dx,y+dy);c.rotate(d+t*4);c.fillStyle=['#e9b75e','#63cee6','#e88f94','#92d2a2'][i%4];c.fillRect(-3,-2,6,9);c.restore()}}

const F=(t,x,y,f,p,m)=>[t,pose(x,y,f,p,m)];
const stories=[
 {id:'water',icon:'💧',name:'Glass theft',context:'Water reminder · rivalry',duration:9.3,beats:[[0,'Tom enters alone','Carries a glass and stops to drink.'],[2.1,'Jerry sneaks in','Approaches from the opposite edge.'],[4.0,'The steal','The glass changes hands; Tom reacts late.'],[7.0,'The punchline','Jerry escapes and Tom misses.']],reminder:'Water break',sub:'Take a sip and get back to work.',remind:7.5,
  tom:[F(0,-120,G,1,'carry','normal'),F(1.7,360,G,1,'carry','normal'),F(2.3,390,G,1,'drink','normal'),F(3.8,390,G,1,'carry','normal'),F(4.35,390,G,1,'reach','shock'),F(4.8,395,G,1,'shock','shock'),F(5.15,395,G,1,'angry','angry'),F(6.4,785,G,1,'run','angry'),F(6.85,899,G,1,'skid','shock'),F(7.2,918,G,1,'skid','shock'),F(7.6,883,G,-1,'angry','angry'),F(9.3,880,G,-1,'idle','angry')],
  jerry:[F(0,1210,G,-1,'idle','normal'),F(2.05,1210,G,-1,'idle','normal'),F(2.7,935,G,-1,'sneak','normal'),F(3.65,510,G,-1,'sneak','normal'),F(4.05,478,G-39,-1,'reach','happy'),F(4.4,532,G-18,1,'grab','happy'),F(4.9,665,G,1,'carry','happy'),F(6.1,1030,G,1,'run','happy'),F(6.65,1130,G,1,'run','happy'),F(6.85,1150,G,1,'run','happy'),F(7.05,1150,G,1,'run','happy'),F(7.4,1150,G,1,'run','happy'),F(7.8,1150,G,1,'run','happy'),F(7.85,-90,G,1,'carry','happy'),F(8.2,140,G,1,'drink','happy'),F(9.3,140,G,1,'drink','happy')],
  draw(t,A,B){let a=hand(A,1),b=hand(B,1),k=ease(t,4.05,4.40);let x=mix(a[0],b[0],k),y=mix(a[1]+6,b[1]+8,k);if(t>=6.7&&t<7.85){x=1200}cup(x,y,t>8.2?-.27:0,t>8.2?.35:.8);particles(900,G,t,6.5,7.25,'dust')}
 },
 {id:'balloon',icon:'🎈',name:'Balloon ambush',context:'Water reminder · rivalry',duration:9.0,beats:[[0,'Tom strolls in','Stops under the corner of the desktop.'],[2.0,'Jerry appears above','Balances a water balloon on the upper ledge.'],[4.2,'Drop, splash!','The balloon falls, Tom looks up too late.'],[6.6,'Jerry celebrates','Tom shakes off the water; the reminder appears.']],reminder:'Hydration check',sub:'A glass of water is better than a surprise shower.',remind:7.0,
  tom:[F(0,-130,G,1,'run','normal'),F(1.8,538,G,1,'idle','normal'),F(4.15,538,G,1,'idle','normal'),F(4.45,538,G,1,'reach','shock'),F(4.85,538,G,1,'shock','shock'),F(5.05,538,G-55,1,'shock','shock'),F(5.35,538,G,1,'wet','shock'),F(6.5,538,G,1,'wet','angry'),F(9,538,G,1,'angry','angry')],
  jerry:[F(0,1200,148,-1,'idle','normal'),F(1.95,1200,148,-1,'carry','normal'),F(2.6,940,148,-1,'carry','normal'),F(3.8,590,148,-1,'carry','normal'),F(4.2,575,148,-1,'reach','happy'),F(4.5,575,148,-1,'shock','happy'),F(5.1,575,148,-1,'laugh','laugh'),F(6.4,575,148,-1,'laugh','laugh'),F(6.9,575,148,-1,'wave','happy'),F(9,575,148,-1,'wave','happy')],
  draw(t,A,B){if(t>1.95){path('#687d92','#314657',2,()=>{c.roundRect(460,148,640,11,3)});line(465,161,1100,161,'#243a4c',3)}if(t<4.2){let h=hand(B,1);balloon(h[0],h[1]+5,.75)}else if(t<4.85){let u=ramp(t,4.2,4.85);balloon(mix(539,540,u),mix(95,256,u*u),.75)}else{particles(540,274,t,4.85,5.7,'water');if(t<7.4)waterDrops(540,306,t);for(let i=0;i<3;i++)if(t<5.6)star(505+i*28,209-12*Math.sin(t*4+i),t+i)}}
 },
 {id:'walk',icon:'🚶',name:'Chase and skid',context:'Movement reminder · rivalry',duration:8.9,beats:[[0,'Jerry leads','Runs into the desktop from the left.'],[1.4,'Tom follows','Tom enters a beat later and closes the gap.'],[4.1,'Sudden reversal','Jerry turns; Tom slides past the target.'],[6.6,'The near miss','Jerry wins and invites the user to move.']],reminder:'Walk & stretch',sub:'Stand up and take a short movement break.',remind:7,
  tom:[F(0,-160,G,1,'run','angry'),F(1.3,-160,G,1,'run','angry'),F(2.6,280,G,1,'run','angry'),F(3.75,680,G,1,'run','angry'),F(4.18,800,G,1,'run','angry'),F(4.75,960,G,1,'skid','shock'),F(5.15,1000,G,1,'skid','shock'),F(5.5,985,G,-1,'angry','angry'),F(6.45,693,G,-1,'run','angry'),F(6.85,590,G,-1,'skid','shock'),F(7.3,600,G,-1,'idle','normal'),F(8.9,600,G,-1,'idle','normal')],
  jerry:[F(0,-105,G,1,'run','happy'),F(1.0,180,G,1,'run','happy'),F(2.6,540,G,1,'run','happy'),F(3.6,859,G,1,'run','happy'),F(4.07,911,G,1,'skid','shock'),F(4.35,899,G-38,-1,'shock','happy'),F(4.68,760,G,-1,'run','happy'),F(5.85,350,G,-1,'run','happy'),F(6.5,208,G,-1,'skid','happy'),F(6.9,220,G,1,'wave','happy'),F(8.9,220,G,1,'wave','happy')],
  draw(t,A,B){particles(960,G,t,4.3,5.2,'dust');particles(210,G,t,6.3,6.9,'dust');if(t>4.14&&t<4.46){for(let i=0;i<3;i++)line(913+i*6,375+i*5,927+i*6,375+i*5,'#ebf1f6',2)}}
 },
 {id:'morning',icon:'🌅',name:'Alarm clock prank',context:'Morning planning · rivalry',duration:9.5,beats:[[0,'Sleepy Tom','Tom walks in slowly and settles down.'],[2.2,'Jerry tiptoes in','He sets an alarm beside Tom.'],[4.5,'RING!','Tom jumps awake and Jerry ducks.'],[7.1,'Start the day','Jerry offers a task list; Tom is not amused.']],reminder:'Morning planning',sub:'Choose your priorities for today.',remind:7.6,
  tom:[F(0,-105,G,1,'sneak','sleep'),F(1.4,400,G,1,'idle','sleep'),F(2.0,400,G,1,'sleep','sleep'),F(4.4,400,G,1,'sleep','sleep'),F(4.75,400,G-88,1,'shock','shock'),F(5.1,400,G-105,1,'shock','shock'),F(5.45,400,G,1,'skid','shock'),F(5.8,400,G,1,'angry','angry'),F(6.5,655,G,1,'run','angry'),F(7.0,725,G,1,'skid','shock'),F(7.4,705,G,-1,'idle','angry'),F(9.5,705,G,-1,'idle','angry')],
  jerry:[F(0,1200,G,-1,'carry','normal'),F(2.15,1200,G,-1,'carry','normal'),F(2.95,909,G,-1,'sneak','normal'),F(3.95,565,G,-1,'carry','happy'),F(4.25,545,G,-1,'reach','happy'),F(4.6,650,G,1,'run','happy'),F(5.3,785,G,1,'run','happy'),F(6.55,1035,G,1,'run','happy'),F(6.8,1150,G,1,'run','happy'),F(7.0,1150,G,1,'run','happy'),F(7.02,-90,G,1,'carry','happy'),F(7.5,186,G,1,'carry','happy'),F(9.5,186,G,1,'carry','happy')],
  draw(t,A,B){if(t<4.2){let h=hand(B,1);alarm(h[0],h[1]+14)}else{alarm(504,G-8,t>4.48&&t<5.3?.22*Math.sin(t*35):0);if(t>4.48&&t<5.35){for(let i=0;i<2;i++)path(null,'#f8cb6d',3,()=>{c.arc(504,391,37+i*11,-Math.PI*.85,-Math.PI*.18)})}}if(t>7.02){let h=hand(B,1);card(h[0]+5,h[1]+8)}if(t>2&&t<4.4){c.fillStyle='#c5d4e0';c.font='bold 23px system-ui';c.fillText('z',445,323-12*Math.sin(t*3));c.font='bold 16px system-ui';c.fillText('z',468,297-12*Math.sin(t*3))}}
 },
 {id:'evening',icon:'🌙',name:'One-night truce',context:'Evening review · friendship',duration:9.8,beats:[[0,'Jerry arrives first','Carries a soft pillow and sits down.'],[2.5,'Tom approaches','Suspicious at first, he stops and looks.'],[4.8,'The truce','Jerry slides the pillow to Tom instead of running.'],[7.2,'Time to rest','They settle side by side without another chase.']],reminder:'Evening review',sub:'Review today and wrap up your work.',remind:7.8,
  tom:[F(0,-130,G,1,'idle','normal'),F(2.5,-130,G,1,'sneak','normal'),F(3.7,442,G,1,'sneak','angry'),F(4.5,485,G,1,'reach','normal'),F(5.3,493,G,1,'idle','happy'),F(6.3,530,G,1,'sit','happy'),F(7.5,530,G,1,'sleep','sleep'),F(9.8,530,G,1,'sleep','sleep')],
  jerry:[F(0,1200,G,-1,'carry','normal'),F(1.5,760,G,-1,'carry','happy'),F(2.2,743,G,-1,'sit','happy'),F(4.6,743,G,-1,'carry','normal'),F(5.1,675,G,-1,'reach','happy'),F(5.65,653,G,-1,'idle','happy'),F(6.5,652,G,-1,'sit','happy'),F(7.3,650,G,-1,'sleep','sleep'),F(9.8,650,G,-1,'sleep','sleep')],
  draw(t,A,B){let h=hand(B,1),k=ease(t,4.8,5.6),x=mix(h[0],567,k),y=mix(h[1],G-25,k);pillow(x,y, -.15*(1-k));if(t>7.4){c.fillStyle='#b8c9d9';c.font='bold 21px system-ui';c.fillText('z',560,302-9*Math.sin(t*3));c.font='bold 14px system-ui';c.fillText('z',593,278-9*Math.sin(t*3))}}
 }
  ,{id:'leak',name:'Leaky bottle revenge',icon:'💧',context:'Water reminder · rivalry',duration:9.4,remind:7.4,reminder:'Water break',sub:'Refill your own bottle — no tricks required.',beats:[[0,'Tom proudly carries a bottle','He stops to take a drink.'],[2.1,'Jerry creeps behind','He reaches for the bottle cap.'],[4.3,'A surprise spray','Tom squeezes the bottle and gets soaked.'],[7.1,'Jerry points to the bottle','Tom gives Jerry an angry look.']],
  tom:[F(0,-140,G,1,'carry','normal'),F(1.8,465,G,1,'carry','happy'),F(3.9,465,G,1,'carry','normal'),F(4.5,465,G,1,'drink','normal'),F(4.9,425,G-32,1,'shock','shock'),F(5.5,370,G,1,'wet','shock'),F(6.4,380,G,1,'wet','angry'),F(7.2,380,G,1,'angry','angry'),F(9.4,380,G,1,'idle','angry')],
  jerry:[F(0,1200,G,-1,'idle','normal'),F(2.0,1200,G,-1,'sneak','normal'),F(3.6,600,G,-1,'sneak','happy'),F(4.1,550,G-22,-1,'reach','happy'),F(4.4,590,G,1,'grab','happy'),F(5.5,800,G,1,'run','happy'),F(6.1,800,G,-1,'laugh','laugh'),F(7.4,800,G,-1,'wave','happy'),F(9.4,800,G,-1,'wave','happy')],
  draw(t,A,B){const a=hand(A,1),b=hand(B,1),k=ease(t,4.6,5.0);const x=mix(a[0],520,k),y=mix(a[1]+10,G-6,k);bottle(x,y,t<4.6?.02:-.8*k,1-.8*ease(t,4.6,5.4),t<4.1);if(t>=4.1&&t<6.1)ellipse(b[0],b[1],8,4,'#de6d50',outline,1.5);if(t>4.55&&t<5.45){for(let i=0;i<13;i++){let u=(t*2+i*.071)%1;ellipse(x-65*u,y-65-32*Math.sin(Math.PI*u)+50*u,2.8,5.6,'#72d6fb',null,0,.8)}}particles(435,275,t,4.85,5.65,'water');if(t>5.1&&t<6.8)waterDrops(380,320,t)}
 },
 {id:'straw',name:'The invisible sip',icon:'🥤',context:'Water reminder · rivalry',duration:9.2,remind:7.4,reminder:'Hydration check',sub:'Take a sip before your glass mysteriously empties.',beats:[[0,'Tom sets down a large glass','He enjoys the moment.'],[2.2,'Jerry sneaks in with a long straw','The straw reaches the glass.'],[4.2,'The water vanishes','Jerry drinks while Tom looks away.'],[7.0,'Caught red-handed','Tom finds an empty glass; Jerry proudly burps.']],
 tom:[F(0,-125,G,1,'carry','happy'),F(1.75,410,G,1,'carry','happy'),F(2.2,410,G,1,'idle','normal'),F(3.9,410,G,-1,'idle','normal'),F(5.4,410,G,-1,'idle','normal'),F(5.9,410,G,1,'reach','shock'),F(6.45,410,G,1,'shock','shock'),F(7.1,410,G,1,'angry','angry'),F(9.2,410,G,1,'angry','angry')],
 jerry:[F(0,1200,G,-1,'carry','normal'),F(2.15,1200,G,-1,'carry','normal'),F(3.6,805,G,-1,'sneak','happy'),F(4,775,G,-1,'drink','happy'),F(5.8,775,G,-1,'drink','happy'),F(6.15,775,G,-1,'shock','shock'),F(6.65,850,G,1,'run','happy'),F(7.0,850,G,-1,'laugh','laugh'),F(9.2,850,G,-1,'wave','happy')],
 draw(t,A,B){const a=hand(A,1),b=hand(B,1),k=ease(t,1.7,2.2),x=mix(a[0],550,k),y=mix(a[1],G-8,k);largeGlass(x,y,1-ease(t,4.0,5.7));if(t>=2.15&&t<6.25){let q=ease(t,3.4,4),hx=b[0],hy=b[1]-8;path(null,'#eec783',6,()=>{c.moveTo(hx,hy);c.lineTo(hx-36,hy);c.lineTo(mix(hx-36,550,q),mix(hy,G-100,q));c.lineTo(mix(hx-36,550,q),mix(hy,G-28,q))});if(t>4&&t<5.7){for(let i=0;i<4;i++){let u=(t*1.6+i*.25)%1;ellipse(mix(550,hx,u),mix(G-100,hy,u),3,3,'#55c6e9')}}}if(t>6.8&&t<7.55){for(let i=0;i<3;i++)ellipse(850+i*14,333-i*12-(t-6.8)*20,5+i*2,5+i*2,'#6fcfea30','#9ee6f8',1.2)}}
 },
 {id:'ice',name:'Ice cube slip',icon:'🧊',context:'Water reminder · rivalry',duration:9.2,remind:7.6,reminder:'Water break',sub:'A cool drink, not a slippery desktop.',beats:[[0,'Jerry carries a tray of ice','One cube drops behind him.'],[2.3,'Tom enters chasing Jerry','He doesn’t notice the ice.'],[4.2,'Slip and spin','Tom slides away from Jerry.'],[7.2,'Ice water reward','Jerry puts the last cube in his glass.']],
 tom:[F(0,1230,G,-1,'idle','normal'),F(2.25,1230,G,-1,'run','angry'),F(3.7,765,G,-1,'run','angry'),F(4.3,550,G,-1,'skid','shock'),F(4.65,430,G-75,-1,'shock','shock'),F(5.0,320,G-40,-1,'skid','shock'),F(5.3,270,G,-1,'sit','shock'),F(6.2,270,G,1,'sit','angry'),F(7.5,270,G,1,'angry','angry'),F(9.2,270,G,1,'idle','angry')],
 jerry:[F(0,1200,G,-1,'carry','normal'),F(1.4,730,G,-1,'carry','happy'),F(2.15,570,G,-1,'carry','happy'),F(2.7,480,G,-1,'shock','shock'),F(3.3,175,G,-1,'run','happy'),F(3.9,150,G,1,'laugh','laugh'),F(5.2,150,G,1,'laugh','laugh'),F(6.4,145,G,1,'carry','happy'),F(7.2,145,G,1,'drink','happy'),F(9.2,145,G,1,'drink','happy')],
 draw(t,A,B){let b=hand(B,1);if(t<2.5){path('#a9b5c8',outline,1.5,()=>c.roundRect(b[0]-25,b[1]-8,50,10,4));iceCube(b[0]-12,b[1]-11,16,.08);iceCube(b[0]+9,b[1]-12,18,-.1)}if(t>=2.05&&t<4.35){let u=ramp(t,2.05,2.65);iceCube(mix(585,550,u),mix(375,G-12,u*u),22,u*.9)}if(t>=4.3&&t<5.0){let u=ramp(t,4.3,5);iceCube(mix(550,670,u),G-12-25*Math.sin(Math.PI*u),20,u*6)}particles(520,G,t,4.22,5.2,'dust');if(t>5.1&&t<6.3)for(let i=0;i<3;i++)star(245+i*22,238+(i%2)*15,t+i);if(t>6.3){cup(b[0],b[1]+8,t>7.1?-.22:0,.75);iceCube(b[0]+2,b[1]-18,10,.1)}}
 },
 {id:'shared',name:'Two cups, one truce',icon:'🤝',context:'Water reminder · friendship',duration:9.1,remind:7.2,reminder:'Water break',sub:'Even rivals take a hydration break.',beats:[[0,'Tom arrives with two cups','Jerry watches suspiciously.'],[2.4,'Jerry comes closer','Tom offers the smaller cup.'],[4.6,'The cups meet','Both pause for a friendly toast.'],[7.0,'Cheers','They drink and settle down.']],
 tom:[F(0,-130,G,1,'carry','normal'),F(1.8,470,G,1,'carry','happy'),F(3.2,470,G,1,'reach','happy'),F(4.3,470,G,1,'reach','happy'),F(5.0,500,G,1,'reach','happy'),F(5.6,500,G,1,'drink','happy'),F(6.9,500,G,1,'carry','happy'),F(9.1,500,G,1,'carry','happy')],
 jerry:[F(0,1200,G,-1,'idle','normal'),F(2.35,1200,G,-1,'sneak','normal'),F(3.4,625,G,-1,'sneak','normal'),F(4.1,625,G-26,-1,'reach','happy'),F(4.8,620,G-34,-1,'reach','happy'),F(5.3,620,G,-1,'drink','happy'),F(6.8,620,G,-1,'carry','happy'),F(7.3,655,G,-1,'wave','happy'),F(9.1,655,G,-1,'wave','happy')],
 draw(t,A,B){let a=hand(A,1),b=hand(B,1),a0=hand(A,0),k=ease(t,3.5,4.2),clink=pulse(t,4.35,5.15),shoot=ease(t,5.55,6.7);let x=mix(a0[0],a[0],clink),y=mix(a0[1]+8,a[1]+3,clink);cup(x,y,-.12*clink,.8-.3*shoot);let sx=mix(a[0],b[0],k),sy=mix(a[1]+10,b[1]+6,k);c.save();c.translate(sx,sy);c.scale(.62,.62);cup(0,0,.13*clink,.8-.3*shoot);c.restore();if(t>4.65&&t<5.25)for(let i=0;i<3;i++)star(555+i*12,290-i*13,t+i)}
 },
 {id:'rope',name:'Jump-rope tangle',icon:'🤸',context:'Movement reminder · rivalry',duration:9.3,remind:7.5,reminder:'Walk & stretch',sub:'Take a short movement break — minus the rope.',beats:[[0,'Jerry drags a jump rope','He invites Tom to exercise.'],[2.3,'Tom accepts the challenge','Jerry spins the rope.'],[4.7,'Tom mistimes a jump','The rope loops around his feet.'],[7.0,'Jerry frees him','Tom gives up while Jerry laughs.']],
 tom:[F(0,-140,G,1,'idle','normal'),F(2.2,-140,G,1,'sneak','normal'),F(3.45,520,G,1,'idle','normal'),F(4.0,520,G-40,1,'shock','happy'),F(4.35,520,G,1,'idle','happy'),F(4.75,520,G-20,1,'shock','shock'),F(5.15,560,G,1,'skid','shock'),F(5.6,590,G,1,'sit','shock'),F(6.6,590,G,1,'sit','angry'),F(7.4,590,G,1,'idle','angry'),F(9.3,590,G,1,'idle','angry')],
 jerry:[F(0,1200,G,-1,'carry','normal'),F(1.5,760,G,-1,'carry','happy'),F(2.4,730,G,-1,'wave','happy'),F(3.45,685,G,-1,'reach','happy'),F(4.85,685,G,-1,'reach','happy'),F(5.4,685,G,-1,'laugh','laugh'),F(6.1,660,G,-1,'reach','happy'),F(6.8,670,G,-1,'carry','happy'),F(7.4,740,G,-1,'wave','happy'),F(9.3,740,G,-1,'wave','happy')],
 draw(t,A,B){let b=hand(B,1);if(t<3.45){path(null,'#d7ae6f',5,()=>{c.moveTo(b[0],b[1]);c.quadraticCurveTo(b[0]+8,G+1,b[0]+105,G-2)})}else if(t<4.95){let p=Math.sin((t-3.45)*Math.PI*2.2);path(null,'#d7ae6f',4,()=>{c.moveTo(b[0],b[1]);c.bezierCurveTo(540,G-120-130*p,390,G-120-130*p,470,G-20);c.quadraticCurveTo(540,G-5,b[0],b[1])})}else if(t<6.75){let k=1-ease(t,6.1,6.75);path(null,'#d7ae6f',4,()=>{c.moveTo(b[0],b[1]);c.quadraticCurveTo(620,G-25,590,G-9)});for(let i=0;i<3;i++)ellipse(590,G-7-i*5,28*k+1,4*k+1,null,'#d7ae6f',3)}else{path(null,'#d7ae6f',4,()=>{c.moveTo(b[0],b[1]);c.quadraticCurveTo(b[0]-35,G-5,b[0]-80,G-2)})}particles(555,G,t,5.08,5.75,'dust')}
 },
 {id:'papers',name:'The deadline avalanche',icon:'📋',context:'Deadline reminder · rivalry',duration:9.5,remind:7.5,reminder:'Upcoming deadlines',sub:'Check your upcoming due dates.',beats:[[0,'Tom enters with a stack of work','He carefully balances the papers.'],[2.4,'Jerry arrives with one extra file','He adds it to the top.'],[4.3,'The stack collapses','Tom is buried in paperwork.'],[7.0,'Jerry points to the task list','Time to finish the actual work.']],
 tom:[F(0,-140,G,1,'carry','normal'),F(1.9,470,G,1,'carry','normal'),F(4.05,470,G,1,'carry','normal'),F(4.5,450,G,1,'shock','shock'),F(5.0,420,G,1,'sit','shock'),F(5.9,420,G,1,'sit','angry'),F(7.0,420,G,1,'angry','angry'),F(9.5,420,G,1,'idle','angry')],
 jerry:[F(0,1200,G,-1,'carry','normal'),F(2.3,1200,G,-1,'carry','normal'),F(3.6,620,G,-1,'carry','happy'),F(4.05,550,G-85,-1,'reach','happy'),F(4.45,620,G-15,1,'shock','shock'),F(5.1,760,G,1,'run','happy'),F(6.0,760,G,-1,'laugh','laugh'),F(7.0,760,G,-1,'carry','happy'),F(9.5,760,G,-1,'carry','happy')],
 draw(t,A,B){let a=hand(A,1),b=hand(B,1);if(t<4.15){for(let i=0;i<7;i++)paper(a[0],a[1]-i*12,i%2?.04:-.04,58);if(t>2.3)paper(b[0],b[1]-4,-.1,42)}else{for(let i=0;i<8;i++){let u=ramp(t,4.15+i*.045,5.5+i*.05),x=mix(480,320+i*36,u),y=mix(280-i*8,G-7,u*u);paper(x,y,(i%2?1:-1)*u*(1.2+i*.22),44+i%3*6)}}if(t>6.3)card(b[0],b[1]+6);if(t>4.4&&t<5.15)for(let i=0;i<3;i++)star(420+i*22,244-i%2*14,t+i)}
 },
 {id:'victory',name:'Victory high five',icon:'🎉',context:'Task completion · friendship',duration:8.9,remind:7.1,reminder:'Task complete',sub:'That is one less thing on your list.',beats:[[0,'Jerry arrives with a trophy','He waits for Tom.'],[2.1,'Tom approaches cautiously','Jerry offers a high five.'],[4.7,'A successful high five','Confetti bursts around the pair.'],[7.0,'Victory pose','They celebrate one completed task.']],
 tom:[F(0,-140,G,1,'idle','normal'),F(2.05,-140,G,1,'sneak','normal'),F(3.5,466,G,1,'idle','normal'),F(4.25,490,G,1,'wave','happy'),F(4.7,500,G-12,1,'reach','happy'),F(5.0,500,G,1,'shock','happy'),F(5.5,500,G,1,'wave','happy'),F(6.2,490,G-30,1,'wave','happy'),F(6.6,490,G,1,'wave','happy'),F(8.9,490,G,1,'wave','happy')],
 jerry:[F(0,1200,G,-1,'carry','normal'),F(1.5,655,G,-1,'carry','happy'),F(3.45,655,G,-1,'carry','happy'),F(4.25,620,G-35,-1,'wave','happy'),F(4.7,600,G-54,-1,'reach','happy'),F(5.05,620,G-12,-1,'shock','happy'),F(5.4,635,G,-1,'wave','happy'),F(6.2,635,G-24,-1,'wave','happy'),F(6.6,635,G,-1,'carry','happy'),F(8.9,635,G,-1,'carry','happy')],
 draw(t,A,B){let b=hand(B,0);if(t<4.0||t>5.4)trophy(b[0],b[1]+3,.65);else trophy(650,G-5,.65);if(t>4.65&&t<5.4)for(let i=0;i<5;i++)star(555+(i-2)*17,299-Math.abs(i-2)*13,t+i);confetti(555,285,t,4.72,7.0)}
 }

];

const approved={W01:stories[0],W02:stories[1],M01:stories[2],AM01:stories[3],PM06:stories[4],W03:stories[5],W04:stories[6],W05:stories[7],W06:stories[8],M02:stories[9],T01:stories[10],C01:stories[11]};
const titles={water:'Water reminder',movement:'Walk / stretch',morning:'Morning planning',evening:'Evening review',entertainment:'Quipmigo',deadline:'Upcoming deadlines'};
canvas.id='duo-desktop-canvas';
Object.assign(canvas.style,{position:'fixed',inset:'0',width:'100%',height:'100%',pointerEvents:'none',visibility:'hidden',zIndex:'100'});
document.body.appendChild(canvas);
let mode='ready',event='',title='',dialogueLine='',scene=null,id='',speed=1,t=0,raf=0,last=null,lastDraw=-Infinity,age=0,root={x:.95,y:.22,radius:.04};
function draw(){
 const w=Math.max(1,Math.round(canvas.clientWidth)),h=Math.max(1,Math.round(canvas.clientHeight)),dpr=Math.min(2,window.devicePixelRatio||1);
 if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr)}
 c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,canvas.width,canvas.height);
 const scale=Math.min(w/W,h/H),x=(w-W*scale)/2,y=h-G*scale-12;
 c.setTransform(scale*dpr,0,0,scale*dpr,x*dpr,y*dpr);
 const A=model(S(t,scene.tom),false,t),B=model(S(t,scene.jerry),true,t+.23);
 drawCharacter(A,false,t);drawCharacter(B,true,t+.23);scene.draw(t,A,B);
 // Report actual visible character bounds in viewport coordinates.
 const points=[A,B].filter(m=>m.p.visible).flatMap(m=>[[-80,-235],[85,-235],[-80,14],[85,14]].map(v=>localToWorld(m,v))).map(([px,py])=>[x+px*scale,y+py*scale]);
 if(points.length){
  const loX=clamp(Math.min(...points.map(p=>p[0]))/w),hiX=clamp(Math.max(...points.map(p=>p[0]))/w);
  const loY=clamp(Math.min(...points.map(p=>p[1]))/h),hiY=clamp(Math.max(...points.map(p=>p[1]))/h);
  root={x:(loX+hiX)/2,y:(loY+hiY)/2,radius:(hiX-loX)/2,radiusY:(hiY-loY)/2};
 }
}
function stop(){if(raf)cancelAnimationFrame(raf);raf=0;last=null;mode='ready';canvas.style.visibility='hidden';canvas.style.opacity='1';c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,canvas.width,canvas.height)}
function schedule(){if(!raf)raf=requestAnimationFrame(tick)}
function tick(ms){
 raf=0;if(mode==='ready')return;
 const dt=last===null?0:Math.min(.25,Math.max(0,(ms-last)/1000));last=ms;
 try{
 if(mode==='entrance'||mode==='talk'){
   t=Math.min(scene.duration,t+dt*speed);
   if(t>=scene.remind)mode='talk';
   if(ms-lastDraw>=30||t===scene.duration){draw();lastDraw=ms}
   if(t===scene.duration){last=null;return}
 }else if(mode==='reaction'){
   age+=dt;if(age>=.65){mode='exit';age=0}
 }else if(mode==='exit'){
   age+=dt;canvas.style.opacity=String(1-clamp(age/.65));if(age>=.65){stop();return}
 }
 schedule();
 }catch(e){console.error('Story renderer failed',e);stop()}
}
return {
 start(o){if(mode!=='ready'||!titles[o.event]||![.5,1,2].includes(Number(o.speed))||!o.joke_text||!approved[o.duo_scene])return false;
   event=o.duo_context==='deadline'?'deadline':o.event;title=titles[event];dialogueLine=String(o.joke_text);id=o.duo_scene;scene=approved[id];speed=Number(o.speed);t=age=0;last=null;lastDraw=-Infinity;mode='entrance';canvas.style.opacity='1';canvas.style.visibility='visible';draw();schedule();return true},
 respond(a,_id,text,_milestone){if(mode!=='talk'||!['done','snooze','dismiss'].includes(a))return false;dialogueLine=String(text||'');title=a==='done'?'Nice work':a==='snooze'?'See you shortly':'See you';mode='reaction';age=0;last=null;schedule();return true},
 stop,pointer(){},
 snapshot(){return {mode,event,title,line:dialogueLine,scene:scene?.name||'',scene_id:id,gag:['PM06','W06','C01'].includes(id)?'truce':'rivalry',dialog:mode==='talk'||mode==='reaction'&&!!dialogueLine,root,backend:'Tom & Jerry / Canvas 2D',raf:!!raf,story_time:t}}
};
}
window.dexDesktop={
 start(o){if((selected&&duo?duo.snapshot():existing.snapshot()).mode!=='ready')return false;
  if(o.character==='duo'){try{existing.stop();if(!duo)duo=makeDuo();selected=true;return duo.start(o)}catch(e){console.error('Duo unavailable',e);if(duo)duo.stop();selected=false;return false}}
  selected=false;return existing.start(o)},
 respond(a,id,text,milestone){return selected?duo.respond(a,id,text,milestone):existing.respond(a,id,text)},
 stop(){if(duo)duo.stop();selected=false;return existing.stop()},
 pointer(x,y){if(selected&&duo)duo.pointer(x,y);else if(existing.pointer)existing.pointer(x,y)},
 snapshot(){return selected?duo.snapshot():existing.snapshot()}
};
})();
// DUO_INTEGRATION_END
