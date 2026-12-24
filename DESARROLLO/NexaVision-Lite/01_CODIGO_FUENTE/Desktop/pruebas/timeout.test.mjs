import {test} from 'node:test';
import assert from 'node:assert/strict';
import {WorkerVision} from '../web/worker-client.mjs';
import {WorkerRecovery} from '../web/recovery.mjs';
import {VisionEngine} from '../web/inference.mjs';
import {EDITION} from '../web/edition.mjs';
test('silent Worker times out and the job is rejected',async()=>{
 const c=new WorkerVision(()=>({postMessage(){},terminate(){}}),async()=>({close(){}}));c.timeouts={first:30,next:10};
 await assert.rejects(c.run('hands',{},true,1),/agotado/);assert.equal(c.pending,null);c.close();
});
test('retries are bounded and reset only after stable inference',()=>{
 const r=new WorkerRecovery({log:()=>{},stable:3});
 assert.deepEqual([1,2,3].map(()=>r.failure('x').delay),[500,1500,4000]);assert.equal(r.failure('x').retry,false);
 r.success();r.success();assert.equal(r.failure('x').retry,false);r.success();r.success();r.success();assert.equal(r.failure('x').retry,true);
});
function mockTypes({failGpuCreate=false,failGpuRun=new Set(),failAllCreate=new Set(),failCpuRun=new Set()}={}){
 const calls=[];
 const make=key=>({
  async createFromOptions(_wasm,opts){
   const d=opts.baseOptions.delegate;calls.push({key,mode:opts.runningMode,delegate:d});
   if(failAllCreate.has(key))throw Error('load failed '+key);
   if(d==='GPU'&&failGpuCreate)throw Error('gpu create failed');
   return {
    recognizeForVideo(){if((d==='GPU'&&failGpuRun.has(key))||(d==='CPU'&&failCpuRun.has(key)))throw Error('run failed '+key+' '+d);return {landmarks:[],gestures:[]}},
    recognize(){if((d==='GPU'&&failGpuRun.has(key))||(d==='CPU'&&failCpuRun.has(key)))throw Error('run failed '+key+' '+d);return {landmarks:[],gestures:[]}},
    detectForVideo(){if((d==='GPU'&&failGpuRun.has(key))||(d==='CPU'&&failCpuRun.has(key)))throw Error('run failed '+key+' '+d);return {landmarks:[],faceLandmarks:[]}},
    detect(){if((d==='GPU'&&failGpuRun.has(key))||(d==='CPU'&&failCpuRun.has(key)))throw Error('run failed '+key+' '+d);return {landmarks:[],faceLandmarks:[]}},
    close(){}
   };
  }
 });
 return {calls,resolver:{forVisionTasks:async()=>({})},types:{hands:[make('hands'),'gesture_recognizer',{}],body:[make('body'),'pose_landmarker_lite',{}],face:[make('face'),'face_landmarker',{}]}};
}
test('GPU->CPU runtime fallback persists for mode switches and subsequent models',async()=>{
 const m=mockTypes({failGpuRun:new Set(['hands'])});
 const engine=new VisionEngine(true,{resolver:m.resolver,types:m.types});
 const first=await engine.run('hands',{},true,1);
 assert.equal(first.delegate,'CPU');assert.equal(first.cold,true);assert.equal(engine.preferGPU,false);
 const second=await engine.run('hands',{},false,2);
 assert.equal(second.delegate,'CPU');assert.equal(second.cold,true);
 assert.equal(m.calls.at(-1).delegate,'CPU');
 assert.equal(m.calls.filter(c=>c.mode==='IMAGE'&&c.delegate==='GPU').length,0);
 if(!EDITION.lite){
  const body=await engine.run('body',{},true,3);
  assert.equal(body.delegate,'CPU');
  assert.equal(m.calls.filter(c=>c.key==='body'&&c.delegate==='GPU').length,0);
 }
 engine.close();
});
test('GPU->CPU create fallback persists across warm calls and other models',async()=>{
 const m=mockTypes({failGpuCreate:true});
 const engine=new VisionEngine(true,{resolver:m.resolver,types:m.types});
 const first=await engine.run('hands',{},true,1);
 assert.equal(first.delegate,'CPU');assert.equal(first.cold,true);assert.equal(engine.preferGPU,false);
 const warm=await engine.run('hands',{},true,2);
 assert.equal(warm.delegate,'CPU');assert.equal(warm.cold,false);
 if(!EDITION.lite){
  await engine.run('face',{},true,3);
  assert.equal(m.calls.filter(c=>c.key==='face'&&c.delegate==='GPU').length,0);
 }
 engine.close();
});
test('secondary model failure isolates cleanly without breaking hands',async()=>{
 const m=mockTypes({failAllCreate:new Set(['body']),failCpuRun:new Set(['face'])});
 const engine=new VisionEngine(false,{resolver:m.resolver,types:m.types});
 const h1=await engine.run('hands',{},true,1);
 assert.equal(h1.degraded,undefined);
 if(EDITION.lite){
  await assert.rejects(engine.run('body',{},true,2),/Lite/);
  await assert.rejects(engine.run('face',{},true,3),/Lite/);
 }else{
  const b=await engine.run('body',{},true,2);
  assert.equal(b.degraded,true);assert.equal(b.disabledKey,'body');assert.deepEqual(b.value,[]);
  const b2=await engine.run('body',{},true,3);
  assert.equal(b2.degraded,true);assert.equal(b2.cold,false);
  const f=await engine.run('face',{},true,4);
  assert.equal(f.degraded,true);assert.equal(f.disabledKey,'face');
  const h2=await engine.run('hands',{},true,5);
  assert.equal(h2.degraded,undefined);assert.equal(h2.delegate,'CPU');
 }
 engine.close();
});
