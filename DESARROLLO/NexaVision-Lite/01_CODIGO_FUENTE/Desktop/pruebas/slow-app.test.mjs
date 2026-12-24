// Real app.js: the main thread is only used after a manual choice.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {VisionEngine} from '../web/inference.mjs';
import {EDITION} from '../web/edition.mjs';
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const until=async(fn,limit=15000)=>{const end=Date.now()+limit;while(!fn()){if(Date.now()>end)throw Error('timeout: '+fn);await wait(10)}};
test('setting is off by default and warns about interruptions',()=>{
 const html=readFileSync(new URL('../web/index.html',import.meta.url),'utf8');
 const tag=html.match(/<input[^>]*id="slow-mode"[^>]*>/)[0];assert.doesNotMatch(tag,/checked/);assert.match(html,/puede provocar interrupciones de imagen/);
});
test('no automatic main thread; manual slow mode',{timeout:60000},async()=>{
 let main=0,block=0;const keys=new Set();
 VisionEngine.prototype.run=async function(key){main++;keys.add(key);if(block){const end=performance.now()+block;while(performance.now()<end);}return {value:[],ms:block,delegate:'CPU'}};
 const elements=new Map(),ctx=new Proxy({},{get:()=>()=>({width:12}),set:()=>true});
 function el(id){
  if(elements.has(id))return elements.get(id);
  const e={id,textContent:'',value:id==='performance'?'fluid':id==='lighting'?'normal':'',checked:['lines','facial','palmas'].includes(id),hidden:false,disabled:false,width:800,height:490,style:{},dataset:{},
   parentElement:{style:{},addEventListener(){}},classList:{add(){},remove(){},toggle(){}},setAttribute(){},removeAttribute(){},addEventListener(){},focus(){},getContext:()=>ctx,getBoundingClientRect:()=>({left:0,top:0,width:300,height:300})};
  elements.set(id,e);return e;
 }
 const video=el('video');let timer,callback,opened=0;
 Object.assign(video,{videoWidth:640,videoHeight:480,readyState:2,currentTime:0,paused:false,ended:false,load(){},
  play:async()=>{clearInterval(timer);timer=setInterval(()=>{video.currentTime+=1/30;const c=callback;callback=null;c?.(performance.now())},33)},pause:()=>clearInterval(timer),requestVideoFrameCallback(c){callback=c;return 1},cancelVideoFrameCallback(){callback=null}});
 const track={stop(){}};
 Object.defineProperty(globalThis,'navigator',{configurable:true,value:{mediaDevices:{getUserMedia:async()=>{opened++;return {getTracks:()=>[track],getVideoTracks:()=>[track]}}}}});
 const links=['inicio','modulos','ajustes','ayuda'].map(id=>{const a=el('nav-'+id);a.dataset.panel=id;return a});
 globalThis.document={getElementById:el,body:el('body'),createElement:()=>el('work'),querySelector:()=>el('nav'),querySelectorAll:()=>links,addEventListener(){}};
 globalThis.window=globalThis;globalThis.addEventListener=()=>{};globalThis.location={search:''};globalThis.matchMedia=()=>({matches:true});
 globalThis.createImageBitmap=async()=>({close(){}});console.warn=()=>{};
 let workers=0,dead=0;const Good=class{constructor(){workers++}postMessage(d){this.t=setTimeout(()=>this.onmessage?.({data:{request:d.request,value:[],ms:5}}),5)}terminate(){dead++;clearTimeout(this.t)}};
 const slow=el('slow-mode'),choose=on=>{slow.checked=on;slow.onchange()};
 await import('../web/app.js');
 try{
  // No OffscreenCanvas: video only.
  globalThis.Worker=Good;delete globalThis.OffscreenCanvas;
  await el('camera').onclick();await wait(400);assert.equal(main,0);assert.equal(workers,0);assert.match(el('hint').textContent,/no admite análisis en segundo plano/);
  // Constructor failure: bounded retries, never the main thread.
  el('stop').onclick();globalThis.OffscreenCanvas=class{};let tries=0;globalThis.Worker=class{constructor(){tries++;throw Error('sin Worker')}};
  await el('camera').onclick();await until(()=>el('hint').textContent.includes('análisis no disponible'));assert.equal(tries,4);assert.equal(main,0);assert.equal(slow.checked,false);
  // Manual choice, camera kept, limited rate, edition capabilities.
  const cameras=opened;choose(true);await wait(3300);assert.ok(main>=4&&main<=8,'runs: '+main);assert.equal(opened,cameras);
  assert.deepEqual([...keys].sort(),EDITION.lite?['hands']:['body','face','hands']);
  // Excessive blocking stops the mode and does not come back.
  block=1600;await until(()=>el('hint').textContent.includes('bloqueos excesivos'));assert.equal(slow.checked,false);
  const n=main;block=0;await wait(1200);assert.equal(main,n);
  // Switching off returns to the unchanged Worker engine.
  globalThis.Worker=Good;choose(true);await wait(100);choose(false);const before=main;await wait(500);assert.ok(workers>=1);assert.equal(main,before);
  choose(true);assert.equal(dead,workers,'Worker released while slow mode is selected');
 }finally{el('stop').onclick();clearInterval(timer)}
});
