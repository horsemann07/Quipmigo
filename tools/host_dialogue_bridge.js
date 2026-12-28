// HOST_DIALOGUE_BEGIN
// Desktop-only adapter. The standalone lab retains its own preview selector.
(function(){
 'use strict';
 const base=window.dexDesktop,oldJoke=joke;
 let forced=null;
 joke=function(e,id){
   if(forced!==null){
     activeJoke=BANK.find(r=>r.id===id)||{style:'banter',text:forced};
     return forced;
   }
   return oldJoke(e,id);
 };
 window.dexDesktop={
   start(o){forced=typeof o.joke_text==='string'?o.joke_text:null;try{return base.start(o)}finally{forced=null}},
   respond(a,id,text,milestone){forced=typeof text==='string'?text:null;try{return base.respond(a,id,text,milestone)}finally{forced=null}},
   stop(){return base.stop()},
   snapshot(){return base.snapshot()},
   pointer(x,y){if(base.pointer)base.pointer(x,y)}
 };
})();
// HOST_DIALOGUE_END
