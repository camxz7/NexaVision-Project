// Pure scheduling/telemetry. A model never queues more than one frame.
const CONFIG={
 'normal-fluid':{cap:448,min:320,max:576,period:[33,330,420]},
 'lite-fluid':{cap:320,min:240,max:384,period:[33,360,440]},
 'lite-economy':{cap:256,min:192,max:320,period:[40,400,500]},
 'lite-balanced':{cap:384,min:256,max:480,period:[40,260,320]},
 fluid:{cap:384,min:256,max:480,period:[33,360,440]},
 economy:{cap:320,min:256,max:480,period:[50,400,500]},
 balanced:{cap:640,min:320,max:800,period:[40,260,320]},
 detail:{cap:1024,min:480,max:1024,period:[55,210,270]}
};
export class RealtimePlan {
 constructor(profile='fluid'){this.reset(profile)}
 reset(profile='fluid'){
  this.config=CONFIG[profile]||CONFIG.fluid;this.cap=this.config.cap;
  this.last={};this.cost={};this.busy=false;this.good=0;this.slow=0;this.handTurns=0;
 }
 choose(now,frame,{handsOnly=false,still=false,skip=[]}={}){
  if(this.busy)return null;
  const all=handsOnly?['hands']:['hands','body','face'];
  const keys=all.filter(k=>!skip.includes(k));
  if(!keys.length)return null;
  const due=keys.filter(key=>{
   const i=all.indexOf(key);
   const old=this.last[key];if(!old)return true;
   if(still||old.frame===frame)return false;
   // Avoid starving hands on slow devices; keep secondary models active.
   const period=this.config.period[i];
   const budget=(this.cost.hands||0)+(this.cost.body||0)+(this.cost.face||0);
   const stretch=i===0?1:Math.max(1,Math.min(3,budget/160));
   return now-old.at>=period*stretch;
  });
  if(!due.length)return null;
  // Unsampled models go first. Afterwards a due secondary model runs at least every
  // third inference, so slow hand inference cannot starve body and face.
  let key=due.find(k=>!this.last[k]);
  if(!key){
   const secondary=due.filter(k=>k!=='hands').sort((a,b)=>this.last[a].at-this.last[b].at)[0];
   key=secondary&&(this.handTurns>=2||!due.includes('hands'))?secondary:due[0];
  }
  this.handTurns=key==='hands'?this.handTurns+1:0;
  this.busy=true;return key;
 }
 complete(key,frame,now,ms,{adapt=true,started=now,latencyMs=null,cold=false}={}){
  this.busy=false;this.last[key]={frame,at:started};
  if(cold)return;
  const metric=Number.isFinite(latencyMs)&&latencyMs>=0?latencyMs:ms;
  if(!Number.isFinite(metric)||metric<0)return;
  this.cost[key]=this.cost[key]===undefined?metric:.8*this.cost[key]+.2*metric;
  if(key!=='hands'||!adapt)return;
  if(metric>62){this.good=0;if(++this.slow>=3){this.cap=Math.max(this.config.min,Math.round(this.cap*.8/16)*16);this.slow=0}}
  else if(metric<28){this.slow=0;if(++this.good>=40){this.cap=Math.min(this.config.max,this.cap+32);this.good=0}}
  else{this.slow=this.good=0}
 }
 abort(){this.busy=false}
}
export function fitSize(w,h,crop,cap){
 const box=crop||[0,0,1,1];w*=box[2];h*=box[3];
 const scale=Math.min(1,cap/Math.max(w,h));
 return [Math.max(1,Math.round(w*scale)),Math.max(1,Math.round(h*scale))];
}
export class LiveMetrics {
 constructor(){this.reset()}
 reset(){this.events={video:[],hands:[],analysis:[],body:[],face:[]};this.wasmMs=null;this.processingMs=null;this.captureToResultMs=null}
 get ms(){return this.wasmMs}
 set ms(v){this.wasmMs=v}
 recordLatency({wasmMs,processingMs,captureToResultMs}={}){
  if(Number.isFinite(wasmMs)&&wasmMs>=0)this.wasmMs=wasmMs;
  if(Number.isFinite(processingMs)&&processingMs>=0)this.processingMs=processingMs;
  if(Number.isFinite(captureToResultMs)&&captureToResultMs>=0)this.captureToResultMs=captureToResultMs;
 }
 mark(key,now){if(!this.events[key]||!Number.isFinite(now))return;this.events[key].push(now);this.trim(key,now)}
 trim(key,now){const a=this.events[key];while(a.length&&a[0]<now-2000)a.shift()}
 fps(key,now){this.trim(key,now);const a=this.events[key];return a.length>1&&now-a.at(-1)<Math.max(250,2*(a.at(-1)-a[0])/(a.length-1))?(a.length-1)*1000/Math.max(1,a.at(-1)-a[0]):0}
 snapshot(now){return Object.fromEntries(Object.keys(this.events).map(k=>[k,this.fps(k,now).toFixed(1)]))}
}
// Data are expired independently: a slow face must not keep a ghost on screen.
// [minimum, maximum] age in ms, measured from frame capture.
export const RESULT_AGE={hands:[450,2000],body:[1250,4000],face:[1250,4000]};
export class Results {
 constructor(){this.clear()}
 clear(){this.items={}}
 // A slow device keeps a result until its replacement is expected, never beyond the maximum.
 put(key,value,at,done=at){
  const [min,max]=RESULT_AGE[key],old=this.items[key],latency=Math.max(0,done-at);
  const gaps=old?[...old.gaps,at-old.at].slice(-8):[];
  const gap=gaps.length?Math.max(...gaps):latency*(key==='hands'?2:6);
  const ttl=latency?Math.min(max,Math.max(min,(gap+latency)*1.25)):min;
  this.items[key]={value,at,ttl,gaps};
 }
 get(key,now,still=false){
  const item=this.items[key];
  return item&&(still||now-item.at<=item.ttl)?item.value:[];
 }
 assemble(now,{still=false,handsOnly=false}={}){
  return {hands:this.get('hands',now,still),body:handsOnly?[]:this.get('body',now,still),face:handsOnly?[]:this.get('face',now,still),fast:handsOnly}
 }
}
