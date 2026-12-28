const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'../assets/desktop_overlay.html'),'utf8');
const source=html.slice(html.indexOf('// DUO_INTEGRATION_BEGIN'),html.indexOf('// DUO_INTEGRATION_END'));
let queue=new Map(),serial=0,ms=0,draws=0,canvases=[],prev='ready';
const cpu=new Proxy({fill:()=>draws++,ellipse(...a){assert(a.every(Number.isFinite));assert(a[2]>=0&&a[3]>=0)}},{get(t,k){return k in t?t[k]:()=>{}}});
const prior={start(){prev='talk';return true},stop(){prev='ready';return true},respond(){prev='ready';return true},pointer(){},snapshot(){return{mode:prev}}};
const session={window:{dexDesktop:prior},document:{createElement:()=>({style:{},clientWidth:1100,clientHeight:650,getContext:()=>cpu}),body:{appendChild(c){canvases.push(c)}}},requestAnimationFrame:cb=>{queue.set(++serial,cb);return serial},cancelAnimationFrame:id=>queue.delete(id),console};
vm.createContext(session);vm.runInContext(source,session);let api=session.window.dexDesktop;
function advance(seconds){for(let i=0;i<Math.ceil(seconds/.1);i++){ms+=100;let batch=[...queue.values()];queue.clear();for(let cb of batch)cb(ms)}}
for(const [id,event,remind,duration] of [['W01','water',7.5,9.3],['W02','water',7,9],['M01','movement',7,8.9],['AM01','morning',7.6,9.5],['PM06','evening',7.8,9.8],['W03','water',7.4,9.4],['W04','water',7.4,9.2],['W05','water',7.6,9.2],['W06','water',7.2,9.1],['M02','movement',7.5,9.3],['T01','entertainment',7.5,9.5],['C01','entertainment',7.1,8.9]]){
 const payload={event,character:'duo',speed:'1',joke_text:'Test',duo_scene:id};
 assert(api.start(payload),id);assert(!api.start(payload));advance(remind-.3);assert.equal(api.snapshot().mode,'entrance',id);assert(!api.snapshot().dialog);
 advance(.6);assert.equal(api.snapshot().mode,'talk',id);assert.equal(api.snapshot().scene_id,id);assert(api.snapshot().dialog);
 const before=draws;advance(duration-remind+1);assert(draws>before,id);assert.equal(api.snapshot().mode,'talk',id);assert.equal(queue.size,0,id);
 assert(api.respond('done','id','Nice'));advance(2);assert.equal(api.snapshot().mode,'ready',id);assert.equal(queue.size,0,id);
}
for(const response of ['snooze','dismiss']){assert(api.start({event:'water',character:'duo',speed:'2',joke_text:'test',duo_scene:'W01'}));advance(4);assert(api.respond(response,'id','Bye'));advance(2);assert.equal(api.snapshot().mode,'ready');}
assert.equal(canvases.length,1);assert.equal(canvases[0].style.visibility,'hidden');assert(api.start({character:'grogu'}));assert.equal(api.snapshot().mode,'talk');api.stop();
assert(api.start({character:'duo',event:'water',speed:'.5',joke_text:'test',duo_scene:'W01'}));advance(14);assert.equal(api.snapshot().mode,'entrance');advance(2);assert.equal(api.snapshot().mode,'talk');api.stop();assert.equal(queue.size,0);
assert(!api.start({character:'duo',event:'water',speed:'1',joke_text:'test',duo_scene:'W15'}));
console.log('PASS: 12 stories, delayed reminders, all responses, speed, idle frames, stop and character switching.');
