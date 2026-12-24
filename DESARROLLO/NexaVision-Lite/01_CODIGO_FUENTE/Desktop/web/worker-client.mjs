// Only one input may be in flight. No unbounded frame queue.
export class WorkerVision {
 constructor(makeWorker=()=>new Worker(new URL('inference-worker.js',import.meta.url)),makeBitmap=canvas=>createImageBitmap(canvas)){
  this.worker=makeWorker();this.makeBitmap=makeBitmap;this.id=0;this.pending=null;this.closed=false;
  this.gpu=true;this.warm=new Set();this.timeouts={first:30000,next:10000};
  this.worker.onmessage=({data})=>{if(this.pending?.id===data.request)this.finish(data.error?Error(data.error):null,data)};
  this.worker.onerror=e=>this.finish(Error(e.message||'Worker no disponible'));
  this.worker.onmessageerror=()=>this.finish(Error('Error de transferencia'));
 }
 finish(error,data){
  const p=this.pending;if(!p)return;this.pending=null;clearTimeout(p.timer);
  error?p.reject(error):p.resolve(data);
 }
 async run(key,canvas,live,ts){
  if(this.closed||this.pending||this.preparing)throw Error('Worker ocupado o cerrado');
  this.preparing=true;let bitmap;
  try{bitmap=await this.makeBitmap(canvas)}finally{this.preparing=false}
  if(this.closed){bitmap.close();throw Error('Worker cerrado')}
  const id=++this.id;
  // The first call of each model also loads it, so it gets more time.
  const loaded=key+':'+live;
  const limit=this.warm.has(loaded)?this.timeouts.next:this.timeouts.first;
  const result=await new Promise((resolve,reject)=>{
   this.pending={id,resolve,reject,timer:setTimeout(()=>this.finish(Error('Tiempo de espera del motor agotado')),limit)};
   try{this.worker.postMessage({request:id,key,bitmap,live,ts,gpu:this.gpu},[bitmap])}
   catch(e){bitmap.close();this.finish(e)}
  });
  this.warm.add(loaded);return result;
 }
 close(){this.closed=true;this.finish(Error('Worker cerrado'));this.worker.terminate()}
}
