import {test} from 'node:test';
import assert from 'node:assert/strict';
const wait=ms=>new Promise(r=>setTimeout(r,ms));
test('mock camera continues during 330ms AI, crop stays explicit, stop terminates worker',async()=>{
 const elements=new Map(), ctx={
  clearRect(){},drawImage(){},beginPath(){},moveTo(){},lineTo(){},stroke(){},arc(){},fill(){},save(){},restore(){},
  strokeRect(){},fillRect(){},fillText(){},measureText(){return {width:12}}
 };
 function el(id){
  if(elements.has(id))return elements.get(id);
  const e={id,textContent:'',value:id==='performance'?'balanced':id==='lighting'?'normal':'',checked:['lines','facial','palmas'].includes(id),
    hidden:false,disabled:false,width:800,height:490,style:{},parentElement:{style:{},addEventListener(){}},
    classList:{add(){},remove(){},toggle(){}},setAttribute(){},removeAttribute(){},addEventListener(name,fn){this['event_'+name]=fn},dataset:{},focus(){},
    setPointerCapture(){},getBoundingClientRect(){return {left:0,top:0,width:300,height:300}},
    getContext(){return {...ctx,canvas:e}}};
  elements.set(id,e);return e;
 }
 const video=el('video');video.videoWidth=640;video.videoHeight=480;video.readyState=2;video.currentTime=0;video.ended=false;
 let captureTimer,callback,frames=0,stopped=0,terminated=0;
 Object.assign(video,{play:async()=>{captureTimer=setInterval(()=>{frames++;video.currentTime+=1/30;const c=callback;callback=null;c?.(performance.now())},33)},pause:()=>clearInterval(captureTimer),load(){},requestVideoFrameCallback(c){callback=c;return 1},cancelVideoFrameCallback(){callback=null}});
 const track={stop(){stopped++}};
 Object.defineProperty(globalThis,'navigator',{configurable:true,value:{userAgent:'Chromium Test',mediaDevices:{getUserMedia:async()=>({getTracks:()=>[track],getVideoTracks:()=>[track]})}}});
 const links=['inicio','modulos','ajustes','ayuda'].map(id=>{const a=el('nav-'+id);a.dataset.panel=id;return a});
 globalThis.document={getElementById:el,body:el('body'),createElement:()=>el('work'),querySelector:()=>el('nav'),querySelectorAll:()=>links};
 globalThis.window=globalThis;globalThis.addEventListener=()=>{};globalThis.location={search:''};globalThis.matchMedia=()=>({matches:true});
 globalThis.OffscreenCanvas=class{};globalThis.createImageBitmap=async()=>({close(){}});
 const requests=[];
 globalThis.Worker=class{
  postMessage(data){requests.push(data.key);this.timer=setTimeout(()=>this.onmessage?.({data:{request:data.request,value:[],delegate:'mock',ms:330}}),330)}
  terminate(){terminated++;clearTimeout(this.timer)}
 };
 await import('../web/app.js');
 try{
  await el('camera').onclick();
  await wait(150);
  assert.equal(video.hidden,false);assert.ok(frames>=3);assert.equal(requests.length,1);
  await wait(1100);
  const stats=el('perf-metrics').textContent;
  assert.match(stats,/Vídeo (2[5-9]|3[0-5])\./);assert.match(stats,/Manos [0-9]+\./);
  const {EDITION}=await import('../web/edition.mjs');
  if(EDITION.lite)assert.ok(requests.every(x=>x==='hands'));else assert.ok(requests.includes('body')&&requests.includes('face'));
  links[2].event_click({preventDefault(){}});assert.equal(el('inicio').hidden,true);assert.equal(el('ajustes').hidden,false);assert.equal(el('stop-global').hidden,false);
  await wait(150);assert.equal(stopped,0);
  links[0].event_click({preventDefault(){}});assert.equal(el('inicio').hidden,false);await wait(70);
  const before=video.hidden;
  el('view').onpointerdown({clientX:100,clientY:100,pointerId:1});el('view').onpointerup({});
  assert.equal(video.hidden,before);
  el('crop-toggle').onclick();el('view').onpointerdown({clientX:60,clientY:70,pointerId:1});el('view').onpointerup({clientX:250,clientY:230});
  await wait(50);assert.equal(el('preview').hidden,false);
  el('reset-view').onclick();await wait(50);assert.equal(el('preview').hidden,true);
 }finally{el('stop').onclick()}
 assert.equal(stopped,1);assert.equal(terminated,1);assert.equal(video.hidden,true);assert.equal(el('perf-metrics').textContent,'—');
});
