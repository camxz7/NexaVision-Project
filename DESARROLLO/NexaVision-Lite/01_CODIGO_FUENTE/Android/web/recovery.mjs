// Bounded Worker restarts. Never falls back to blocking main-thread inference.
export class WorkerRecovery {
 constructor({delays=[500,1500,4000],stable=20,log=(...a)=>console.warn(...a)}={}){
  this.delays=delays;this.stable=stable;this.log=log;this.history=[];this.reset();
 }
 reset(){this.attempts=0;this.ok=0}
 record(text){this.history.push(text);if(this.history.length>50)this.history.shift();this.log('[NexaVision motor] '+text)}
 failure(error){
  this.ok=0;const cause=String(error?.message||error);
  if(this.attempts>=this.delays.length){this.record('sin recuperación: '+cause);return {retry:false}}
  const delay=this.delays[this.attempts++];
  // First retry keeps the GPU; later ones ask the Worker for CPU.
  const gpu=this.attempts<2;
  this.record('fallo: '+cause+' · reintento '+this.attempts+'/'+this.delays.length+' en '+delay+' ms ('+(gpu?'GPU':'CPU')+')');
  return {retry:true,delay,gpu,attempt:this.attempts};
 }
 success(){if(this.attempts&&++this.ok>=this.stable){this.record('motor estable');this.reset()}}
}
