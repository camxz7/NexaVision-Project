import {test} from 'node:test';
import assert from 'node:assert/strict';
import {RealtimePlan,LiveMetrics,Results,fitSize} from '../web/realtime.mjs';
import {WorkerVision} from '../web/worker-client.mjs';
test('first frame prioritizes hands',()=>assert.equal(new RealtimePlan().choose(0,1),'hands'));
test('busy rejects all concurrent requests',()=>{const p=new RealtimePlan();p.choose(0,1);assert.equal(p.choose(100,42),null)});
test('secondary models take turns',()=>{const p=new RealtimePlan();for(const k of ['hands','body','face']){assert.equal(p.choose(0,1),k);p.complete(k,1,0,0)}assert.equal(p.choose(1000,1),null)});
test('fast only hands',()=>{const p=new RealtimePlan();p.choose(0,1,{handsOnly:true});p.complete('hands',1,20,20,{started:0});assert.equal(p.choose(40,2,{handsOnly:true}),'hands')});
test('fast same frame ignored',()=>{const p=new RealtimePlan();p.choose(0,1,{handsOnly:true});p.complete('hands',1,20,20);assert.equal(p.choose(100,1,{handsOnly:true}),null)});
test('still image each model once',()=>{const p=new RealtimePlan();for(const k of ['hands','body','face']){assert.equal(p.choose(0,1,{still:true}),k);p.complete(k,1,0,0,{adapt:false})}assert.equal(p.choose(1000,3,{still:true}),null)});
test('slow inference shrinks input after consecutive misses',()=>{const p=new RealtimePlan();for(let i=0;i<3;i++)p.complete('hands',i,100*i,100);assert.ok(p.cap<384)});
test('caps bounded on sustained slow inference',()=>{const p=new RealtimePlan();for(let i=0;i<60;i++)p.complete('hands',i,100*i,100);assert.equal(p.cap,256)});
test('stable fast execution can recover resolution',()=>{const p=new RealtimePlan();for(let i=0;i<120;i++)p.complete('hands',i,30*i,10);assert.equal(p.cap,480)});
test('profile reset clears history',()=>{const p=new RealtimePlan();p.choose(0,1);p.reset('detail');assert.equal(p.cap,1024);assert.equal(p.choose(0,1),'hands')});
test('started time not completion controls next request',()=>{const p=new RealtimePlan();p.choose(0,1,{handsOnly:true});p.complete('hands',1,60,60,{started:0});assert.equal(p.choose(61,2,{handsOnly:true}),'hands')});
test('fit portrait preserves ratio',()=>assert.deepEqual(fitSize(720,1280,null,384),[216,384]));
test('fit does not upscale',()=>assert.deepEqual(fitSize(160,120,null,384),[160,120]));
test('fit crop preserves ratio',()=>assert.deepEqual(fitSize(640,480,[0,0,.5,1],384),[256,384]));
test('results expire independent of face',()=>{const r=new Results();r.put('hands',[1],0);r.put('face',[2],0);assert.deepEqual(r.assemble(500),{hands:[],body:[],face:[2],fast:false})});
test('still results persist',()=>{const r=new Results();r.put('hands',[1],0);assert.deepEqual(r.get('hands',9000,true),[1])});
test('priority mode hides secondary results',()=>{const r=new Results();r.put('face',[1],0);assert.deepEqual(r.assemble(1,{handsOnly:true}).face,[])});
test('new source clears data',()=>{const r=new Results();r.put('hands',[1],0);r.clear();assert.deepEqual(r.get('hands',1),[])});
test('30 captured fps separate from 3 detector fps',()=>{const m=new LiveMetrics();for(let i=0;i<=60;i++)m.mark('video',i*1000/30);for(let i=0;i<=6;i++)m.mark('hands',i*1000/3);assert.equal(m.snapshot(2000).video,'30.0');assert.equal(m.snapshot(2000).hands,'3.0')});
test('stopped source rate drops to zero',()=>{const m=new LiveMetrics();m.mark('video',0);m.mark('video',33);assert.equal(m.snapshot(600).video,'0.0')});
test('abort frees scheduler without queuing',()=>{const p=new RealtimePlan();p.choose(0,1);p.abort();assert.equal(p.choose(0,2),'hands')});
function fake(){
 const w={messages:[],postMessage(d,t){this.messages.push([d,t])},terminate(){this.terminated=true}};
 const c=new WorkerVision(()=>w,async()=>({close(){}}));
 return [c,w];
}
test('worker transfers single bitmap and receives matching result',async()=>{const [c,w]=fake();const job=c.run('hands',{},true,1);await Promise.resolve();const [msg,transfer]=w.messages[0];assert.equal(transfer[0],msg.bitmap);w.onmessage({data:{request:msg.request,value:[1],ms:20}});assert.deepEqual((await job).value,[1]);c.close()});
test('worker prevents parallel acquisition and pending jobs',async()=>{const [c,w]=fake();const job=c.run('hands',{},true,1);await assert.rejects(c.run('face',{},true,1),/ocupado/);await Promise.resolve();w.onmessage({data:{request:1,value:[]}});await job;c.close()});
test('worker errors propagated for fallback',async()=>{const [c,w]=fake();const job=c.run('hands',{},true,1);await Promise.resolve();w.onmessage({data:{request:1,error:'GPU unavailable'}});await assert.rejects(job,/GPU unavailable/);c.close()});
test('worker close rejects active job and terminates',async()=>{const [c,w]=fake();const job=c.run('hands',{},true,1);await Promise.resolve();c.close();await assert.rejects(job,/cerrado/);assert.ok(w.terminated)});
test('worker ignores obsolete response IDs',async()=>{const [c,w]=fake();const job=c.run('hands',{},true,1);await Promise.resolve();w.onmessage({data:{request:0,value:['stale']}});assert.ok(c.pending);w.onmessage({data:{request:1,value:['fresh']}});assert.deepEqual((await job).value,['fresh']);c.close()});
test('resolution adapts using real E2E processing latency instead of WASM-only ms',()=>{
 const p=new RealtimePlan('normal-fluid');const start=p.cap;
 for(let i=1;i<=3;i++)p.complete('hands',i,i*200,15,{started:i*200-120,latencyMs:120});
 assert.ok(p.cap<start,`expected cap < ${start}, got ${p.cap}`);
});
test('cold-start model load does not shrink resolution or pollute cost',()=>{
 const p=new RealtimePlan('normal-fluid');const start=p.cap;
 for(let i=1;i<=5;i++)p.complete('hands',i,i*500,5000,{started:i*500-5000,latencyMs:5000,cold:true});
 assert.equal(p.cap,start);assert.equal(p.cost.hands,undefined);
});
test('LiveMetrics keeps WASM, processing and capture-to-result latencies separate',()=>{
 const m=new LiveMetrics();
 m.recordLatency({wasmMs:18,processingMs:42,captureToResultMs:75});
 assert.equal(m.wasmMs,18);assert.equal(m.ms,18);assert.equal(m.processingMs,42);assert.equal(m.captureToResultMs,75);
 m.reset();
 assert.equal(m.wasmMs,null);assert.equal(m.processingMs,null);assert.equal(m.captureToResultMs,null);
});
test('scheduler skips disabled secondary models without starving hands',()=>{
 const p=new RealtimePlan('normal-fluid');
 const picked=[];
 for(let i=1;i<=6;i++){
  const k=p.choose(i*100,i,{skip:['body']});
  picked.push(k);p.complete(k,i,i*100+10,10,{started:i*100});
 }
 assert.ok(picked.includes('hands')&&picked.includes('face'));
 assert.ok(!picked.includes('body'));
});
