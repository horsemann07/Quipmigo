const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'../assets/desktop_overlay.html'),'utf8');
const a=html.indexOf('// GROGU_INTEGRATION_BEGIN'),b=html.indexOf('// GROGU_INTEGRATION_END');
assert(a>0&&b>a);
let queue=new Map(),serial=0,ms=0,calls=0,draws=0,canvases=[];
const gl=new Proxy({getShaderParameter:()=>true,getProgramParameter:()=>true,getAttribLocation:(p,k)=>k==='p'?0:1,getUniformLocation:(p,k)=>k,createBuffer:()=>({}),createProgram:()=>({}),createShader:()=>({}),uniformMatrix4fv:(k,t,a)=>assert(a.length===16&&Array.from(a).every(Number.isFinite)),uniform3fv:(k,a)=>assert(a.length===3&&Array.from(a).every(Number.isFinite)),uniform1f:(k,n)=>assert(Number.isFinite(n)),drawArrays:(m,o,c)=>{assert(c>0);draws++}},{get(t,k){return k in t?t[k]:typeof k==='string'&&k===k.toUpperCase()?1:()=>{}}});
let spMode='ready';const spider={start(o){calls++;spMode='talk';return true},stop(){spMode='ready';return true},respond(){spMode='ready';return true},snapshot(){return{mode:spMode,backend:'Spider'}}};
const ctx={window:{dexDesktop:spider},document:{createElement:()=>({style:{},clientWidth:1920,clientHeight:1080,getContext:()=>gl,addEventListener(){}}),body:{appendChild(c){canvases.push(c)}}},location:{hash:''},devicePixelRatio:1,requestAnimationFrame:cb=>{queue.set(++serial,cb);return serial},cancelAnimationFrame:id=>queue.delete(id),console};
vm.createContext(ctx);vm.runInContext(html.slice(a,b),ctx);let api=ctx.window.dexDesktop;
function advance(seconds){for(let i=0;i<Math.ceil(seconds/.1);i++){ms+=100;const batch=[...queue.values()];queue.clear();for(let cb of batch)cb(ms)}}
const payload={event:'water',character:'spider',speed:'1',joke_text:'Test joke'};
assert(api.start(payload));assert.equal(calls,1);assert.equal(canvases.length,0);api.stop();
for(const event of ['water','movement','morning','evening','entertainment'])for(const response of ['done','snooze','dismiss']){
 assert(api.start({...payload,event,character:'grogu'}));assert.equal(api.snapshot().mode,'entrance');
 assert(!api.start({...payload,character:'grogu'}));advance(3.5);assert.equal(api.snapshot().mode,'talk');assert.equal(api.snapshot().line,'Test joke');api.pointer(.4,.9);
 advance(5.5);assert.equal(api.snapshot().mode,'talk');assert(api.respond(response,'x','Reaction'));assert.equal(api.snapshot().line,'Reaction');
 advance(6);assert.equal(api.snapshot().mode,'ready');assert.equal(queue.size,0);assert.equal(canvases[0].style.visibility,'hidden');
}
assert(draws>0);assert.equal(canvases.length,1);
assert(api.start({...payload,character:'grogu',speed:'2'}));advance(1.8);assert.equal(api.snapshot().mode,'talk');api.stop();assert.equal(queue.size,0);
for(let i=0;i<13;i++){assert(api.start({...payload,character:'grogu',event:'entertainment',grogu_preview:i,speed:'2'}));advance(1.8);assert.equal(api.snapshot().mode,'talk');advance(3.5);assert(api.respond('dismiss','x','Bye'));advance(3);assert.equal(api.snapshot().mode,'ready');}
assert(api.start(payload));assert(!api.start({...payload,character:'grogu'}));api.stop();
console.log('PASS: 15 reminder/response combinations, 13 individual skills, pointer, speed, busy rejection, stop and character switches (mock WebGL).');
