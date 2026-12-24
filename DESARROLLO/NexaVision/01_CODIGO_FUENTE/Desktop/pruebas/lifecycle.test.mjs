// Real app.js with simulated DOM, camera and Worker.
import {test} from 'node:test';
import assert from 'node:assert/strict';
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const until=async(fn,limit=12000)=>{const end=Date.now()+limit;while(!fn()){if(Date.now()>end)throw Error('timeout: '+fn);await wait(10)}};
test('background pause, resume and Worker recovery',{timeout:60000},async()=>{
 const elements=new Map(),ctx=new Proxy({},{get:(_,k)=>k==='measureText'?()=>({width:12}):()=>{},set:()=>true});
 function el(id){
  if(elements.has(id))return elements.get(id);
  const e={id,textContent:'',value:id==='performance'?'fluid':id==='lighting'?'normal':'',checked:['lines','facial','palmas'].includes(id),hidden:false,disabled:false,width:800,height:490,style:{},dataset:{},
   parentElement:{style:{},addEventListener(){}},classList:{add(){},remove(){},toggle(){}},setAttribute(){},removeAttribute(){},addEventListener(n,f){this['event_'+n]=f},focus(){},
   getContext:()=>ctx,getBoundingClientRect:()=>({left:0,top:0,width:300,height:300})};
  elements.set(id,e);return e;
 }
 const video=el('video');let timer,callback,frames=0;
 Object.assign(video,{videoWidth:640,videoHeight:480,readyState:2,currentTime:0,paused:false,ended:false,load(){},
  play:async()=>{clearInterval(timer);timer=setInterval(()=>{frames++;video.currentTime+=1/30;const c=callback;callback=null;c?.(performance.now())},33)},
  pause:()=>clearInterval(timer),requestVideoFrameCallback(c){callback=c;return 1},cancelVideoFrameCallback(){callback=null}});
 const screenEvents=[],pauseAcks=[];
 const tracks=[];let calls=0,open=0,maxOpen=0,gate=null;
 const getUserMedia=async()=>{calls++;open++;maxOpen=Math.max(maxOpen,open);if(gate)await gate;open--;const t={live:true,stop(){this.live=false}};tracks.push(t);return {getTracks:()=>[t],getVideoTracks:()=>[t]}};
 const live=()=>tracks.filter(t=>t.live).length;
 Object.defineProperty(globalThis,'navigator',{configurable:true,value:{mediaDevices:{getUserMedia}}});
 const links=['inicio','modulos','ajustes','ayuda'].map(id=>{const a=el('nav-'+id);a.dataset.panel=id;return a});
 const doc={visibilityState:'visible',getElementById:el,body:el('body'),createElement:()=>el('work'),querySelector:()=>el('nav'),querySelectorAll:()=>links,addEventListener(n,f){this['event_'+n]=f}};
 globalThis.document=doc;globalThis.window=globalThis;globalThis.addEventListener=()=>{};globalThis.location={search:''};globalThis.matchMedia=()=>({matches:true});
 globalThis.Puente={canShare:()=>false,share(){},stopShare(){},setKeepScreenOn(on){screenEvents.push(!!on)},confirmPause(seq){pauseAcks.push({seq,live:live()})}};
 globalThis.OffscreenCanvas=class{};globalThis.createImageBitmap=async()=>({close(){}});
 let failing=false,degradeBody=false,requests=0;const requestKeys=[],workers=[],logs=[];console.warn=m=>logs.push(m);
 globalThis.Worker=class{constructor(){workers.push(this)}
  postMessage(d){requests++;requestKeys.push(d.key);this.gpu=d.gpu;this.t=setTimeout(()=>this.onmessage?.({data:failing?{request:d.request,error:'fallo simulado'}:(degradeBody&&d.key==='body'?{request:d.request,value:[],delegate:'mock',ms:0,degraded:true,disabledKey:'body',modelError:'pose error',cold:true}:{request:d.request,value:[],delegate:'mock',ms:20,cold:false})}),20)}
  terminate(){this.dead=true;clearTimeout(this.t)}};
 const page=state=>{doc.visibilityState=state;doc.event_visibilitychange()};
 await import('../web/app.js');
 try{
  await el('camera').onclick();await until(()=>requests>2);
  assert.equal(calls,1);assert.equal(live(),1);

  page('hidden');assert.equal(live(),0);assert.equal(el('hint').textContent,'Cámara en pausa');
  let before=requests;await wait(250);assert.equal(requests,before,'no inference while paused');

  page('visible');await until(()=>requests>before);assert.equal(calls,2);assert.equal(live(),1);assert.equal(workers.length,1,'engine reused');

  // Repeated events while the stream is pending must not open a second camera.
  let release;gate=new Promise(r=>release=r);
  page('hidden');page('visible');window.onNativeResume();page('visible');page('hidden');page('visible');
  release();gate=null;await until(()=>live()===1);await wait(100);
  assert.equal(calls,3);assert.equal(maxOpen,1);

  // Hidden while the stream is pending: released on arrival, reopened on return.
  gate=new Promise(r=>release=r);window.onNativePause();window.onNativeResume();window.onNativePause();release();gate=null;await wait(100);
  assert.equal(live(),0);window.onNativeResume();await until(()=>live()===1);

  // Both signals must clear before the camera reopens.
  window.onNativePause();page('hidden');page('visible');await wait(50);assert.equal(live(),0);window.onNativeResume();await until(()=>live()===1);

  // Stop while paused stays stopped.
  page('hidden');el('stop').onclick();calls=0;page('visible');await wait(100);assert.equal(calls,0);assert.equal(live(),0);

  // Menu navigation keeps the same stream.
  await el('camera').onclick();await wait(100);const made=calls;links[2].event_click({preventDefault(){}});await wait(150);assert.equal(live(),1);links[0].event_click({preventDefault(){}});await wait(100);assert.equal(calls,made);

  // Recovery: one failure restarts the Worker.
  let count=workers.length;failing=true;await until(()=>logs.some(l=>l.includes('reintento 1/3')));failing=false;
  await until(()=>workers.length===count+1);before=requests;await until(()=>requests>before+3);assert.ok(workers.at(-2).dead);

  // Persistent failure: bounded retries, then video only, never the main thread.
  el('stop').onclick();logs.length=0;count=workers.length;failing=true;await el('camera').onclick();
  await until(()=>el('hint').textContent.includes('análisis no disponible'),15000);
  assert.equal(workers.length-count,4);assert.ok(workers.slice(count).every(w=>w.dead));assert.equal(workers.at(-1).gpu,false);
  assert.ok(logs.some(l=>l.includes('sin recuperación')));
  before=requests;const painted=frames;await wait(1500);assert.equal(requests,before);assert.ok(frames>painted+30);assert.equal(live(),1);

  // Stop and start again gives a fresh set of retries.
  failing=false;el('stop').onclick();await el('camera').onclick();before=requests;await until(()=>requests>before+2);

  // NV-01: native pause confirms only after camera tracks stop, and toggles keep-screen-on.
  assert.equal(screenEvents.at(-1),true);
  pauseAcks.length=0;window.onNativePause(7);
  assert.deepEqual(pauseAcks,[{seq:7,live:0}]);
  assert.equal(screenEvents.at(-1),false);
  window.onNativeResume();await until(()=>live()===1&&screenEvents.at(-1)===true);
  assert.equal(screenEvents.at(-1),true);

  // NV-03: separated latency metrics appear in telemetry without mixing labels.
  await until(()=>el('perf-metrics').textContent.includes('WASM '));
  const perf=el('perf-metrics').textContent;
  assert.match(perf,/WASM \d+ ms/);assert.match(perf,/proc \d+ ms/);assert.match(perf,/captura→res \d+ ms/);

  // NV-08: degraded secondary model keeps hands alive without restarting the Worker.
  const {EDITION}=await import('../web/edition.mjs');
  if(!EDITION.lite){
   el('stop').onclick();degradeBody=true;requestKeys.length=0;const wBefore=workers.length;
   await el('camera').onclick();
   await until(()=>requestKeys.includes('body'));
   await until(()=>el('secondary').textContent.includes('postura desactivada'));
   assert.equal(workers.length-wBefore,1,'worker not restarted on secondary degradation');
   const bodyCalls=requestKeys.filter(k=>k==='body').length;
   const handsBefore=requestKeys.filter(k=>k==='hands').length;
   await until(()=>requestKeys.filter(k=>k==='hands').length>handsBefore+3);
   assert.equal(requestKeys.filter(k=>k==='body').length,bodyCalls,'degraded model is skipped');
   degradeBody=false;
  }
 }finally{el('stop').onclick();clearInterval(timer)}
});
