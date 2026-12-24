import {drawConnections,imagePoint,selection} from './performance.mjs';
import {RealtimePlan,fitSize,LiveMetrics,Results} from './realtime.mjs';
import {SlowEngine,SlowModeBlocked} from './slow-mode.mjs';
import {WorkerVision} from './worker-client.mjs';
import {WorkerRecovery} from './recovery.mjs';
import {FingerTrail} from './trail.mjs';
import {EDITION} from './edition.mjs';
import {panelOf,nextPanel,showPanel} from './navigation.mjs';
import {GestureConfirmation} from './confirmation.mjs';
import {enhance} from './vision-extra.mjs';
import {display} from './anatomia.mjs';
import {visible,filter,gesture,Movement} from './rules.mjs';
const tracker=new Movement(),trail=new FingerTrail(),confirmation=new GestureConfirmation(EDITION.confirmation);let handSequence=0;
import {GestureRecognizer, PoseLandmarker, FaceLandmarker} from './vision_bundle.mjs';
const $=id=>document.getElementById(id);
const view=$('view'), ctx=view.getContext('2d'), video=$('video');
const work=document.createElement('canvas'), raw=work.getContext('2d');
const python=new URLSearchParams(location.search).get('motor')==='python';
const mobile=window.Puente;
if(mobile)document.body.classList.add('native');
if(EDITION.lite)document.body.classList.add('lite');
const preview=$('preview'),previewCtx=preview.getContext('2d');
$('performance').value=mobile||matchMedia('(max-width:720px)').matches?EDITION.mobileProfile:EDITION.defaultProfile;
const profile=()=>EDITION.lite?'lite-'+$('performance').value:($('performance').value==='fluid'?'normal-fluid':$('performance').value);
const plan=new RealtimePlan(profile()),results=new Results(),metrics=new LiveMetrics();
const recovery=new WorkerRecovery();let retryAt=0,retryGpu=true,analysisOff=false,offNotice='';
const disabledModels=new Set();let warmHands=false;
const keepScreen=on=>{try{mobile?.setKeepScreenOn?.(!!on)}catch{}};
const secondaryStatus=()=>{if(!disabledModels.size)return '';const names={body:'postura',face:'rostro'};return [...disabledModels].map(k=>(names[k]||k)+' desactivada').join(', ')+' · manos activas'};
const hidden={page:false,native:false},background=()=>hidden.page||hidden.native;
let cameraKind='',cameraGen=0,paused=false,acquiring=null,resumeFile=false;
const setText=(id,text)=>{const e=$(id);if(e.textContent!==text)e.textContent=text};
let cropping=false;
function cropMode(active){cropping=active;drag=null;$('stage').classList.toggle('is-cropping',active);$('crop-toggle').setAttribute('aria-pressed',String(active));$('crop-toggle').textContent=active?'Cancelar':'Recortar'}
$('mode').textContent=python?'PYTHON LOCAL':'LOCAL';
setText('brand-name',EDITION.name);setText('build-version',EDITION.version);document.title=EDITION.name+' · Visión local';
if(EDITION.lite){for(const key of ['facial','brazos','cuerpo','zoom','extended','fast'])$(key).checked=false;setText('edition-description','Detección de una mano, dedos y gestos. Motor reducido para mayor fluidez.');setText('quality-note','Se muestran gestos confirmados; rostro y postura no están incluidos en Lite.');}
const words={Closed_Fist:'Puño cerrado',Open_Palm:'Palma abierta',Pointing_Up:'Índice arriba',
 Thumb_Up:'Pulgar arriba',Thumb_Down:'Pulgar abajo',Victory:'Victoria (V)',ILoveYou:'Seña ILY'};
const status=t=>{if($('hint').textContent!==t)$('hint').textContent=t};
let source,token=0,crop,drag,last,url,engine,engineLabel='';
let loopTimer,videoCallback,epoch=0,frame=0,lastFrameId=null,lastPreview=-1,lastPublication=0,lastArrival=0,lastOverlay=0,still=false,processing=false,delegate='',pythonResult=null;
const navLinks=[...document.querySelectorAll('.bottom-nav a')];
let activePanel='inicio';
function navigate(panel,{focus=false,scroll=true}={}){
 const next=panelOf(panel),changed=activePanel!==next;
 activePanel=showPanel(next,$,navLinks);
 $('stop-global').hidden=activePanel==='inicio'||$('stop').disabled;
 if(changed){cropMode(false);refresh();lastArrival=performance.now()}
 if(scroll)window.scrollTo?.(0,0);
 if(focus)navLinks.find(a=>a.dataset.panel===next)?.focus();
}
for(const a of navLinks){
 a.addEventListener('click',e=>{e.preventDefault();navigate(a.dataset.panel)});
 a.addEventListener('keydown',e=>{const next=nextPanel(activePanel,e.key);if(next){e.preventDefault();navigate(next,{focus:true})}});
}
$('brand-name').parentElement.addEventListener('click',e=>{e.preventDefault();navigate('inicio')});
navigate('inicio',{scroll:false});
if(mobile){
 $('file').hidden=true;
 $('share').textContent='Compartir aplicación';
 $('intro').textContent='Con permiso, elige solo la app de la llamada. Usa pantalla dividida para ver ambas. Sin audio ni grabación.';
 if(!mobile.canShare()){$('share').hidden=true;$('intro').textContent='En este dispositivo usa la cámara. Compartir una app requiere Android 14 o posterior.'}
}
function priority(){return EDITION.lite||(!python && $('fast').checked && !still)}
if(python)$('fast').parentElement.style.display='none';
// Only the Worker runs automatically. The main thread is used solely by the manual slow mode.
function makeEngine(){
 if(engine||analysisOff||retryAt)return;
 if(python){engineLabel='Python local';return}
 if($('slow-mode').checked){
  try{engine=new SlowEngine({lite:EDITION.lite});engineLabel='Modo lento'}catch(e){stopSlow(e)}
  return;
 }
 if(!window.Worker||!window.OffscreenCanvas||!window.createImageBitmap){
  analysisOff=true;engineLabel='Sin segundo plano';offNotice='Vídeo activo · este equipo no admite análisis en segundo plano. Puedes activar el modo lento en Ajustes.';setText('secondary','Motor: '+engineLabel);return;
 }
 try{engine=new WorkerVision();engineLabel='Segundo plano'}catch(e){workerFailed(e)}
}
function stopSlow(error){
 console.warn('[NexaVision modo lento] '+(error?.message||error));
 engine?.close();engine=null;delegate='';analysisOff=true;engineLabel='Modo lento detenido';
 offNotice=error instanceof SlowModeBlocked?'Modo lento detenido por bloqueos excesivos. El vídeo sigue activo.':'Modo lento detenido por un error. El vídeo sigue activo.';
 $('slow-mode').checked=false;results.clear();setText('secondary','Motor: '+engineLabel);
}
function workerFailed(error){
 engine?.close();engine=null;delegate='';
 const next=recovery.failure(error);
 if(next.retry){retryAt=performance.now()+next.delay;retryGpu=next.gpu;engineLabel='Reiniciando motor ('+next.attempt+')'}
 else{analysisOff=true;engineLabel='Análisis detenido'}
 setText('secondary','Motor: '+engineLabel);
}
function restartWorker(now){
 if(!retryAt||now<retryAt)return;
 retryAt=0;
 try{engine=new WorkerVision();engine.gpu=retryGpu;engineLabel='Segundo plano'}catch(e){workerFailed(e)}
}
async function detect(key,live,ts,currentEngine){
 if(python){
  const blob=await new Promise(r=>work.toBlob(r,'image/jpeg',.82));
  const result=await fetch('/frame',{method:'POST',body:blob,signal:AbortSignal.timeout(12000)});
  if(!result.ok)throw Error('Motor Python sin respuesta');
  return {value:await result.json(),ms:performance.now()-ts,delegate:'Python'};
 }
 return currentEngine.run(key,work,live,ts);
}
function trace(arr,links,color,thin=false){
 drawConnections(ctx,arr,links,visible,view.width,view.height,color,thin);
}
function render(r,update=true){
 const note=secondaryStatus()||r.secondary?.status||'';
 setText('secondary','Motor: '+engineLabel+(delegate?' · '+delegate:'')+(note?' · '+note:''));
 const {body:b,face:f,hands}=filter(r);
 ctx.clearRect(0,0,view.width,view.height);
 if($('lines').checked){
  if(!EDITION.lite)trace(b,PoseLandmarker.POSE_CONNECTIONS,'#52ffd2');
  for(const h of hands)trace(h.p,GestureRecognizer.HAND_CONNECTIONS,'#ff396a');
  if(!EDITION.lite)for(const links of [FaceLandmarker.FACE_LANDMARKS_FACE_OVAL,FaceLandmarker.FACE_LANDMARKS_LIPS,
   FaceLandmarker.FACE_LANDMARKS_LEFT_EYE,FaceLandmarker.FACE_LANDMARKS_RIGHT_EYE])trace(f,links,'#ffcf66',true);
 }
 const raised=[15,16].filter(i=>visible(b[i])&&visible(b[i-4])&&b[i][1]<b[i-4][1]-.05).length;
 setText('body',r.fast?'En pausa · prioridad manos':raised===2?'Ambas manos arriba':raised?'Una mano arriba':b.length?'Postura detectada':'Sin postura clara');
 const ordered=[...hands].sort((a,b)=>a.p[9][0]-b.p[9][0]);
 const special=$('extended').checked;
 const names=ordered.map(h=>gesture(h,special));
 const labels=special?{Closed_Fist:'Piedra',Open_Palm:'Papel',Victory:'Tijera'}:words;
 const now=performance.now();
 confirmation.window=Math.max(650,results.items.hands?.ttl||0);
 if(update)confirmation.observe(ordered,names,now,++handSequence);else if(!hands.length)confirmation.clear();
 const confirmed=confirmation.read(ordered,names,now,still);
 setText('hands',confirmed.map(name=>name&&labels[name]?labels[name]:'Gesto sin confirmar').join('\n')||'Sin manos detectadas');
 let faceText=r.fast?'En pausa · prioridad manos':'Sin rostro claro';
 if(f.length){
  const w=view.width,h=view.height;
  const width=Math.max(1,Math.abs(f[291][0]-f[61][0])*w);
  faceText=Math.abs(f[13][1]-f[14][1])*h/width>.17?'Boca abierta':'Rostro visible';
  if($('zoom').checked){
   const x=f[13][0]*w,y=f[13][1]*h,box=w*.4;
   if(work.width&&work.height)ctx.drawImage(work,(x-width)*work.width/w,(y-width/2)*work.height/h,2*width*work.width/w,width*work.height/h,6,6,box,box/2);
   ctx.strokeStyle='#ffcf66';ctx.strokeRect(6,6,box,box/2);
  }
 }
 setText('face',faceText);display(ctx,ordered,b,f);
 if($('trail').checked){if(update){
  // With slow inference the accepted gap follows the hand result age, up to 900 ms.
  trail.gap=Math.min(900,Math.max(450,results.items.hands?.ttl||0));trail.push(hands,performance.now())}trail.draw(ctx,performance.now(),view.width,view.height)}
 if(update)setText('motion',tracker.step({body:b,face:f,hands},performance.now()));
}
function stop(msg='Captura detenida'){
 token++;epoch++;clearTimeout(loopTimer);
 cameraKind='';cameraGen++;paused=resumeFile=analysisOff=false;offNotice='';acquiring=null;retryAt=0;recovery.reset();disabledModels.clear();warmHands=false;keepScreen(false);
 if(videoCallback!=null&&video.cancelVideoFrameCallback)video.cancelVideoFrameCallback(videoCallback);
 videoCallback=null;engine?.close();engine=null;
 // The canvas belongs to the old job until its promise settles.
 metrics.reset();plan.reset(profile());results.clear();cropMode(false);
 $('crop-toggle').disabled=$('reset-view').disabled=true;setText('perf-metrics','—');
 tracker.reset();trail.reset();confirmation.clear();frame=0;lastFrameId=null;lastPreview=-1;lastArrival=lastOverlay=lastPublication=0;pythonResult=null;
 if(mobile)mobile.stopShare();
 video.srcObject?.getTracks().forEach(t=>t.stop());video.srcObject=null;
 video.pause();video.removeAttribute('src');video.load();video.hidden=true;preview.hidden=true;
 if(url)URL.revokeObjectURL(url);
 url=source=last=crop=drag=null;still=false;delegate='';engineLabel='';
 view.width=800;view.height=490;$('empty').hidden=false;
 $('stop').disabled=$('reset').disabled=true;
 $('detalle').hidden=true;$('detalle').textContent='';
 for(const k of ['body','hands','face','motion'])setText(k,'—');
 $('stop-global').hidden=true;$('mode').classList.remove('active');setText('mode',python?'PYTHON LOCAL':'LOCAL');
 status(msg);
}
function fail(e){
 const messages={NotAllowedError:'Permiso denegado o selección cancelada.',NotFoundError:'No hay cámara disponible.',
  NotReadableError:'Cámara ocupada o bloqueada. Cierra otras aplicaciones y vuelve a probar.',
  TimeoutError:'El motor tardó demasiado. Vuelve a iniciar la captura.'};
 stop(messages[e.name]||'No se pudo iniciar. '+e.message);
}
function countFrame(now){
 frame++;lastArrival=now;metrics.mark('video',now);
}
function watchVideo(id){
 if(!video.requestVideoFrameCallback)return;
 if(videoCallback!=null&&video.cancelVideoFrameCallback)video.cancelVideoFrameCallback(videoCallback);
 const tick=(now)=>{
  if(id!==token)return;
  countFrame(now);videoCallback=video.requestVideoFrameCallback(tick);
 };
 videoCallback=video.requestVideoFrameCallback(tick);
}
function geometry(){
 if(!source)return null;
 const sw=source.videoWidth||source.naturalWidth,sh=source.videoHeight||source.naturalHeight;
 if(!sw||!sh)return null;
 const [x,y,w,h]=crop||[0,0,1,1];
 return {sw,sh,x,y,w,h};
}
function displayFrame(g){
 const direct=source===video&&!crop;
 const light=$('lighting').value==='low'?'brightness(1.3) contrast(1.08)':'';
 if(video.style.filter!==light)video.style.filter=light;
 if(preview.style.filter!==light)preview.style.filter=light;
 video.hidden=source!==video;preview.hidden=direct;
 const [dw,dh]=fitSize(g.sw,g.sh,crop,960);
 if(view.width!==dw||view.height!==dh){view.width=dw;view.height=dh;lastOverlay=0}
 if(direct)return;
 // Only crop/projection/photo need a separate preview copy.
 if(lastPreview===frame)return;
 lastPreview=frame;
 if(preview.width!==dw||preview.height!==dh){preview.width=dw;preview.height=dh}
 previewCtx.drawImage(source,g.x*g.sw,g.y*g.sh,g.w*g.sw,g.h*g.sh,0,0,dw,dh);

}
function publish(now){
 if(now-lastPublication<500)return;
 lastPublication=now;
 const m=metrics.snapshot(now);
 const times=[
  metrics.wasmMs==null?'':'WASM '+Math.round(metrics.wasmMs)+' ms',
  metrics.processingMs==null?'':'proc '+Math.round(metrics.processingMs)+' ms',
  still||metrics.captureToResultMs==null?'':'captura→res '+Math.round(metrics.captureToResultMs)+' ms'
 ].filter(Boolean).join(' · ');
 setText('perf-metrics',still?(times?'Imagen fija · '+times:'Imagen fija'):
  'Vídeo '+m.video+' FPS · Manos '+(python?'—':m.hands)+' FPS'+(EDITION.lite?'':' · Postura '+(python?'—':m.body)+'/s · Rostro '+(python?'—':m.face)+'/s')+(times?' · '+times:'')+' · análisis ≤ '+(engine instanceof SlowEngine?engine.cap:plan.cap)+' px');
}
async function analyze(id,g,key,stamp,revision,capturedAt=stamp){
 processing=true;const jobEngine=engine,frameAt=frame,live=!still;
 try{
  const [dw,dh]=fitSize(g.sw,g.sh,crop,jobEngine instanceof SlowEngine?jobEngine.cap:plan.cap);
  if(work.width!==dw||work.height!==dh){work.width=dw;work.height=dh}
  raw.drawImage(source,g.x*g.sw,g.y*g.sh,g.w*g.sw,g.h*g.sh,0,0,dw,dh);
  if($('lighting').value==='low'){
   const pixels=raw.getImageData(0,0,dw,dh);enhance(pixels.data,'low');raw.putImageData(pixels,0,0);
  }
  const r=await detect(key,live,stamp,jobEngine);
  if(id!==token||revision!==epoch)return;
  const now=performance.now();
  if(r.degraded&&r.disabledKey&&r.disabledKey!=='hands'){
   disabledModels.add(r.disabledKey);delete results.items[r.disabledKey];plan.abort();
   if(r.delegate)delegate=r.delegate;
   console.warn('[NexaVision modelo] '+r.disabledKey+' desactivado: '+(r.modelError||'error'));
   if(!drag){last=results.assemble(now,{still,handsOnly:priority()});render(last,false);lastOverlay=now}
   return;
  }
  const processingMs=Math.max(0,now-stamp);
  const captureMs=Math.max(0,now-Math.min(stamp,capturedAt||stamp));
  const isCold=!!r.cold;
  plan.complete(key,frameAt,now,r.ms,{adapt:live&&!(jobEngine instanceof SlowEngine)&&!isCold,started:stamp,latencyMs:processingMs,cold:isCold});
  if(key==='hands')warmHands=true;
  metrics.recordLatency({wasmMs:r.ms,processingMs,captureToResultMs:captureMs});
  delegate=r.delegate;metrics.mark('analysis',now);
  if(python){pythonResult=r.value;for(const k of ['hands','body','face'])results.put(k,r.value[k],capturedAt,now)}
  else {if(jobEngine instanceof WorkerVision)recovery.success();results.put(key,r.value,capturedAt,now);metrics.mark(key,now)}
  if(!drag){
   last=results.assemble(now,{still,handsOnly:priority()});if(python)last.secondary=pythonResult?.secondary;
   // Confirmation of hand gestures advances only on new hand observations.
   render(last,python||key==='hands');lastOverlay=now;
  }
 }catch(e){
  if(id!==token)return;
  plan.abort();
  if(jobEngine instanceof WorkerVision){
   if(jobEngine===engine){
    if(key!=='hands'&&warmHands&&!EDITION.lite){
     disabledModels.add(key);delete results.items[key];
     console.warn('[NexaVision modelo] '+key+' aislado tras fallo del Worker: '+(e?.message||e));
    }
    workerFailed(e);
   }
  }
  else if(jobEngine instanceof SlowEngine){if(jobEngine===engine)stopSlow(e)}
  else fail(e);
 }finally{
  processing=false;
  // A settings change invalidated this job while retaining the engine.
  if(id===token&&revision!==epoch)plan.abort();
 }
}
function loop(id){
 if(id!==token||paused)return;
 try{
  const now=performance.now();
  if(activePanel!=='inicio'){loopTimer=setTimeout(()=>loop(id),120);return}
  if(source===video&&video.readyState>=2){
   const q=video.getVideoPlaybackQuality?.();const frameId=q&&q.totalVideoFrames>0?q.totalVideoFrames-q.droppedVideoFrames:video.currentTime;
   if(!video.requestVideoFrameCallback&&frameId!==lastFrameId){lastFrameId=frameId;countFrame(now)}
   else if(!frame&&lastFrameId!==frameId){lastFrameId=frameId;countFrame(now)}
  }
  restartWorker(now);
  const g=geometry();
  if(g){
   displayFrame(g);$('empty').hidden=true;$('crop-toggle').disabled=false;
   if(!drag&&!processing&&frame>0&&(python||engine&&(!engine.ready||engine.ready(now)))){
    const key=plan.choose(now,frame,{handsOnly:python||priority(),still,skip:[...disabledModels]});
    if(key)void analyze(id,g,key,now,epoch,still?now:(lastArrival||now));
   }
   if(!drag&&last&&now-lastOverlay>180&&!still){
    last=results.assemble(now,{handsOnly:priority()});render(last,false);lastOverlay=now;
   }
   if(lastArrival&&now-lastArrival>1600&&!still&&!video.ended){
    results.clear();tracker.reset();trail.reset();confirmation.clear();last=null;ctx.clearRect(0,0,view.width,view.height);
    $('detalle').hidden=true;for(const k of ['body','hands','face','motion'])setText(k,'—');
    status('Sin imagen reciente. Esperando la señal…');
   }else if(analysisOff)status(offNotice||'Vídeo activo · análisis no disponible. Detén e inicia para reintentar, o activa el modo lento en Ajustes.');
   else if(retryAt)status('Recuperando el motor de detección…');
   else if(!processing||last)status(video.ended?'Fin del video':still?'Imagen de prueba':'En vivo');
  }
  publish(now);
  loopTimer=setTimeout(()=>loop(id),still?80:16);
 }catch(e){if(id===token)fail(e)}
}
async function playWithTimeout(){
 let timer;
 try{
  await Promise.race([video.play(),new Promise((_,reject)=>{
   timer=setTimeout(()=>reject(Error('No llegan imágenes. Revisa la cámara y vuelve a intentarlo.')),10000);
  })]);
 }finally{clearTimeout(timer)}
}
function startLoop(id){clearTimeout(loopTimer);loop(id)}
// A single request in flight. A stream that arrives late or in background is released.
function acquireCamera(){
 if(acquiring)return acquiring;
 const id=token;
 const job=(async()=>{
  while(id===token&&!background()){
   const gen=cameraGen;
   const stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'user',width:{ideal:mobile?640:960},height:{ideal:mobile?480:720},frameRate:{ideal:30,max:30}},audio:false});
   if(id!==token||background()){stream.getTracks().forEach(t=>t.stop());continue}
   stream.getVideoTracks()[0].onended=()=>{if(id===token)stop()};
   video.srcObject=stream;source=video;video.hidden=false;
   try{await playWithTimeout()}catch(e){if(id===token&&gen===cameraGen)throw e;continue}
   if(id===token&&gen===cameraGen){paused=false;return true}
  }
  return false;
 })().finally(()=>{if(acquiring===job)acquiring=null});
 return acquiring=job;
}
async function activateCamera(id){
 try{
  if(!await acquireCamera()||id!==token)return;
  keepScreen(true);makeEngine();refresh();lastArrival=performance.now();watchVideo(id);status('Preparando detección local…');startLoop(id);
 }catch(e){if(id===token)fail(e)}
}
function suspend(){
 keepScreen(false);
 if(cameraKind==='camera'){
  paused=true;clearTimeout(loopTimer);
  const stream=video.srcObject;
  if(stream){
   cameraGen++;
   if(videoCallback!=null&&video.cancelVideoFrameCallback)video.cancelVideoFrameCallback(videoCallback);
   videoCallback=null;
   stream.getTracks().forEach(t=>{t.onended=null;t.stop()});video.srcObject=null;
   refresh();
  }
  status('Cámara en pausa');
 }else if(source===video&&!video.srcObject&&!video.paused){video.pause();resumeFile=true}
 // Shared windows and projection stay active: the user is looking at another app.
}
function resume(){
 if(cameraKind==='camera'&&paused)void activateCamera(token);
 else if(resumeFile){resumeFile=false;video.play()?.catch(()=>{})}
}
function setHidden(which,value){hidden[which]=value;background()?suspend():resume()}
document.addEventListener?.('visibilitychange',()=>setHidden('page',document.visibilityState==='hidden'));
window.onNativePause=seq=>{setHidden('native',true);if(seq!=null)mobile?.confirmPause?.(seq)};
window.onNativeResume=()=>setHidden('native',false);
async function start(kind,file){
 stop('Preparando la fuente…');const id=token;$('stop').disabled=false;
 $('stop-global').hidden=activePanel==='inicio';$('mode').classList.add('active');setText('mode','CAPTURA');
 try{
  if(kind==='share'&&mobile){mobile.share();keepScreen(true);status('Elige una sola aplicación y vuelve en pantalla dividida.')}
  else if(file){
   url=URL.createObjectURL(file);
   if(file.type.startsWith('image/')){still=true;source=new Image();source.src=url;await source.decode();if(id===token)countFrame(performance.now())}
   else {video.src=url;source=video;video.hidden=false;await playWithTimeout();if(id===token)keepScreen(true)}
  }else{
   if(kind==='share'&&!navigator.mediaDevices?.getDisplayMedia)throw Error('El navegador no permite compartir ventanas. Prueba Mi cámara.');
   if(!navigator.mediaDevices?.getUserMedia)throw Error('Abre la URL local de NexaVision con un navegador compatible.');
   if(kind!=='share'){cameraKind='camera';await activateCamera(id);return}
   const stream=await navigator.mediaDevices.getDisplayMedia({video:true,audio:false});
   if(id!==token){stream.getTracks().forEach(t=>t.stop());return}
   stream.getVideoTracks()[0].onended=()=>{if(id===token)stop()};
   video.srcObject=stream;source=video;video.hidden=false;await playWithTimeout();if(id===token)keepScreen(true);
  }
  if(id!==token)return;
  makeEngine();if(source===video)watchVideo(id);if(id===token){status('Preparando detección local…');loop(id)}
 }catch(e){if(id===token)fail(e)}
}
window.onProjectionFrame=async data=>{
 const id=token,img=new Image();img.src='data:image/jpeg;base64,'+data;
 try{await img.decode();if(id===token&&!$('stop').disabled){source=img;countFrame(performance.now())}}catch(e){if(id===token)fail(e)}finally{mobile.ack()}
};
window.onProjectionEnd=()=>stop('Proyección finalizada o cancelada.');
$('camera').onclick=()=>start('camera');$('share').onclick=()=>start('share');
$('file').onclick=()=>$('pick').click();
$('pick').onchange=e=>{const f=e.target.files[0];if(f)start('file',f);e.target.value=''};
$('stop').onclick=$('stop-global').onclick=()=>stop();window.addEventListener('pagehide',()=>stop());
function pos(e){
 return imagePoint(e.clientX,e.clientY,view.getBoundingClientRect(),view.width,view.height);
}
$('crop-toggle').onclick=()=>{if(!source)return;if(crop){resetCrop();return}cropMode(!cropping)};
view.onpointerdown=e=>{if(source&&cropping&&e.isPrimary!==false){const p=pos(e);if(p){drag=p;view.setPointerCapture(e.pointerId)}}};
view.onpointermove=e=>{
 if(!drag)return;
 const point=pos(e);if(!point)return;const [x,y]=point;ctx.clearRect(0,0,view.width,view.height);ctx.strokeStyle='white';ctx.lineWidth=2;
 ctx.strokeRect(drag[0]*view.width,drag[1]*view.height,(x-drag[0])*view.width,(y-drag[1])*view.height);
};
function refresh(){
 epoch++;plan.reset(profile());results.clear();tracker.reset();trail.reset();confirmation.clear();
 last=null;lastPreview=-1;lastOverlay=0;lastPublication=0;pythonResult=null;
 ctx.clearRect(0,0,view.width,view.height);
 for(const k of ['body','hands','face','motion'])setText(k,'—');
 $('detalle').hidden=true;
 // Keep real video FPS history separate from revised detector settings.
 for(const k of ['hands','analysis','body','face'])metrics.events[k]=[];
 metrics.wasmMs=metrics.processingMs=metrics.captureToResultMs=null;
}
view.onpointerup=e=>{
 if(!drag)return;
 const box=selection(drag,pos(e));cropMode(false);
 if(box){crop=box;$('reset').disabled=$('reset-view').disabled=false;}
 refresh();
};
view.onpointercancel=()=>{cropMode(false);refresh()};
function resetCrop(){cropMode(false);crop=null;$('reset').disabled=$('reset-view').disabled=true;refresh()}
$('reset').onclick=$('reset-view').onclick=resetCrop;
$('fast').onchange=()=>{
 if($('fast').checked){$('zoom').checked=false;$('brazos').checked=false;$('cuerpo').checked=false;$('facial').checked=false}
 $('detalle').hidden=true;refresh();
};
for(const id of ['dedos','brazos','cuerpo','facial','palmas']){
 $(id).onchange=()=>{
  if(!['dedos','palmas'].includes(id)&&$(id).checked&&!python&&$('fast').checked){
   $('fast').checked=false;
   if(source===video||mobile)refresh();
  }
  if(last)render(last,false);
 };
}
$('zoom').addEventListener('change',()=>{if($('zoom').checked&&!python&&$('fast').checked){$('fast').checked=false;refresh()}});
$('extended').onchange=()=>{confirmation.clear();if(last)render(last,false)};
$('trail').onchange=()=>{trail.reset();if(last)render(last,false)};
for(const s of ['lines','zoom'])$(s).onchange=()=>{if(last)render(last,false)};

$('lighting').onchange=()=>refresh();
// Manual switch between the Worker and the slow mode. The camera is not restarted.
if(python)$('slow-mode').parentElement.style.display='none';
$('slow-mode').onchange=()=>{
 engine?.close();engine=null;delegate='';engineLabel='';analysisOff=false;offNotice='';retryAt=0;recovery.reset();
 refresh();if(source)makeEngine();
};
$('performance').onchange=()=>refresh();
