import {FilesetResolver,GestureRecognizer,PoseLandmarker,FaceLandmarker} from './vision_bundle.mjs';
import {EDITION} from './edition.mjs';
const MODELS={hands:[GestureRecognizer,'gesture_recognizer',{numHands:EDITION.maxHands,minHandDetectionConfidence:.6,minHandPresenceConfidence:.6,minTrackingConfidence:.6}],body:[PoseLandmarker,'pose_landmarker_lite',{}],face:[FaceLandmarker,'face_landmarker',{}]};
const pts=(arr,pose=false)=>(arr||[]).map(p=>[p.x,p.y,pose?(p.visibility??1):1]);
export class VisionEngine{
 constructor(preferGPU=true,{resolver=FilesetResolver,types=MODELS}={}){
  this.preferGPU=preferGPU;this.resolver=resolver;this.types=types;
  this.models=new Map();this.disabled=new Map();this.times={};this.wasm=null;this.closed=false;
 }
 async model(key,mode,forceCPU=false){
  if(this.closed)throw Error('Motor cerrado');
  const current=this.models.get(key);
  if(current&&current.mode===mode&&!forceCPU)return {entry:current,loaded:false};
  if(current){current.task.close();this.models.delete(key)}
  if(EDITION.lite&&key!=='hands')throw Error('Detector no incluido en Lite');
  const [Type,name,opts]=this.types[key];
  this.wasm??=await this.resolver.forVisionTasks(new URL('wasm',import.meta.url).href);
  let failure;const tryGPU=this.preferGPU&&!forceCPU;
  for(const delegate of (tryGPU?['GPU','CPU']:['CPU'])){
   try{
    const task=await Type.createFromOptions(this.wasm,{baseOptions:{delegate,modelAssetPath:new URL('models/'+name+'.task',import.meta.url).href},runningMode:mode,...opts});
    if(this.closed){task.close();throw Error('Motor cerrado')}
    // Persist GPU -> CPU fallback for subsequent models and mode switches.
    if(tryGPU&&delegate==='CPU')this.preferGPU=false;
    const entry={task,mode,delegate};this.models.set(key,entry);return {entry,loaded:true};
   }catch(e){failure=e}
  }
  throw failure;
 }
 disableModel(key,error){
  const current=this.models.get(key);
  if(current){current.task.close();this.models.delete(key)}
  const reason=String(error?.message||error||'Error de modelo');
  this.disabled.set(key,reason);
  return {value:[],ms:0,delegate:this.preferGPU?'GPU':'CPU',degraded:true,disabledKey:key,modelError:reason,cold:true};
 }
 async run(key,frame,live,ts){
  if(this.closed)throw Error('Motor cerrado');
  if(EDITION.lite&&key!=='hands')throw Error('Detector no incluido en Lite');
  const secondary=key!=='hands';
  if(secondary&&this.disabled.has(key)){
   return {value:[],ms:0,delegate:this.preferGPU?'GPU':'CPU',degraded:true,disabledKey:key,modelError:this.disabled.get(key),cold:false};
  }
  const mode=live?'VIDEO':'IMAGE';let loaded=false,entry;
  try{({entry,loaded}=await this.model(key,mode))}catch(error){
   if(this.closed||!secondary)throw error;
   return this.disableModel(key,error);
  }
  const execute=()=>{
   const {task}=entry;let result;
   const time=this.times[key]=Math.max(ts,(this.times[key]??-1)+1);
   if(key==='hands'){
    result=live?task.recognizeForVideo(frame,time):task.recognize(frame);
    return result.landmarks.map((p,i)=>({p:pts(p),name:result.gestures[i]?.[0]?.categoryName,score:result.gestures[i]?.[0]?.score}));
   }
   result=live?task.detectForVideo(frame,time):task.detect(frame);
   return key==='body'?pts(result.landmarks[0],true):pts(result.faceLandmarks[0]);
  };
  let start=performance.now(),value;
  try{value=execute()}catch(error){
   if(entry.delegate!=='GPU'){
    if(this.closed||!secondary)throw error;
    return this.disableModel(key,error);
   }
   this.preferGPU=false;
   try{
    ({entry}=await this.model(key,mode,true));loaded=true;start=performance.now();value=execute();
   }catch(cpuError){
    if(this.closed||!secondary)throw cpuError;
    return this.disableModel(key,cpuError);
   }
  }
  return {value,ms:performance.now()-start,delegate:entry.delegate,cold:loaded};
 }
 close(){this.closed=true;for(const x of this.models.values())x.task.close();this.models.clear()}
}
