// Classic worker: the bundled MediaPipe WASM loader uses importScripts().
let engine;
self.onmessage=async ({data})=>{
 const {request,key,bitmap,live,ts,gpu}=data;
 try{
  if(!engine){
   const {VisionEngine}=await import('./inference.mjs');
   if(!self.OffscreenCanvas)throw Error('OffscreenCanvas no disponible');
   engine=new VisionEngine(gpu!==false);
  }
  const result=await engine.run(key,bitmap,live,ts);
  self.postMessage({request,...result});
 }catch(e){self.postMessage({request,error:String(e?.message||e)})}
 finally{bitmap?.close()}
};
