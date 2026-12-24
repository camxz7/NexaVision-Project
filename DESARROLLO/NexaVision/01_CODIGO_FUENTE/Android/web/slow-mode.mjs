// Optional main-thread engine, only used when the person enables it in Settings.
// A synchronous inference cannot be interrupted: excessive blocking is detected afterwards.
import {VisionEngine} from './inference.mjs';
export const SLOW_LIMITS={cap:{normal:256,lite:224},interval:500,idle:4,block:400,streak:3,hardBlock:1500,load:10000};
export class SlowModeBlocked extends Error{}
export class SlowEngine{
 constructor({lite=false,create=()=>new VisionEngine(false),now=()=>performance.now(),limits=SLOW_LIMITS,log=(...a)=>console.warn(...a)}={}){
  this.cap=lite?limits.cap.lite:limits.cap.normal;this.limits=limits;this.now=now;this.log=log;
  this.engine=create();this.warm=new Set();this.slow=0;this.nextAt=0;
 }
 ready(now){return now>=this.nextAt}
 async run(key,frame,live,ts){
  const L=this.limits,id=key+':'+live,loading=!this.warm.has(id),start=this.now();
  this.nextAt=Infinity;let blocked=0;
  try{
   const result=await this.engine.run(key,frame,live,ts);blocked=this.now()-start;this.warm.add(id);
   this.slow=!loading&&blocked>L.block?this.slow+1:0;
   if(blocked>(loading?L.load:L.hardBlock)||this.slow>=L.streak){
    const text='bloqueo de '+Math.round(blocked)+' ms';this.log('[NexaVision modo lento] detenido: '+text);
    throw new SlowModeBlocked(text);
   }
   return result;
  }finally{this.nextAt=start+Math.max(L.interval,(blocked||this.now()-start)*L.idle)}
 }
 close(){this.engine.close()}
}
