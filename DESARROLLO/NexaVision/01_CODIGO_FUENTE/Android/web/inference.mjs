import {FilesetResolver,GestureRecognizer,PoseLandmarker,FaceLandmarker} from './vision_bundle.mjs';
import {EDITION} from './edition.mjs';
const MODELS={hands:[GestureRecognizer,'gesture_recognizer',{numHands:EDITION.maxHands,minHandDetectionConfidence:.6,minHandPresenceConfidence:.6,minTrackingConfidence:.6}],body:[PoseLandmarker,'pose_landmarker_lite',{}],face:[FaceLandmarker,'face_landmarker',{}]};
const pts=(arr,pose=false)=>(arr||[]).map(p=>[p.x,p.y,pose?(p.visibility??1):1]);
export class VisionEngine{
 constructor(preferGPU=true){this.preferGPU=preferGPU;this.models=new Map();this.times={};this.wasm=null;this.closed=false}
 async model(key,mode,forceCPU=false){
  if(this.closed)throw Error('Motor cerrado');
  const current=this.models.get(key);
  if(current&&current.mode===mode&&!forceCPU)return current;
  if(current){current.task.close();this.models.delete(key)}
  if(EDITION.lite&&key!=='hands')throw Error('Detector no incluido en Lite');
  const [Type,name,opts]=MODELS[key];
  this.wasm??=await FilesetResolver.forVisionTasks(new URL('wasm',import.meta.url).href);
  let failure;
  for(const delegate of (this.preferGPU&&!forceCPU?['GPU','CPU']:['CPU'])){
   try{
    const task=await Type.createFromOptions(this.wasm,{baseOptions:{delegate,modelAssetPath:new URL('models/'+name+'.task',import.meta.url).href},runningMode:mode,...opts});
    if(this.closed){task.close();throw Error('Motor cerrado')}
    const value={task,mode,delegate};this.models.set(key,value);return value;
   }catch(e){failure=e}
  }
  throw failure;
 }
 async run(key,frame,live,ts){
  const mode=live?'VIDEO':'IMAGE';let entry=await this.model(key,mode);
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
   if(entry.delegate!=='GPU')throw error;
   entry=await this.model(key,mode,true);start=performance.now();value=execute();
  }
  return {value,ms:performance.now()-start,delegate:entry.delegate};
 }
 close(){this.closed=true;for(const x of this.models.values())x.task.close();this.models.clear()}
}
