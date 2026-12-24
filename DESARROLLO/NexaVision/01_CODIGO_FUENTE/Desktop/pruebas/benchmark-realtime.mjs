// Deterministic capacity model, not an inference or hardware benchmark.
import {RealtimePlan} from '../web/realtime.mjs';
const duration=15000,fps=30;
function simulate(cost,handsOnly){
 const p=new RealtimePlan('fluid'),n={hands:0,body:0,face:0};
 let active=null,frame=0;
 for(let t=0;t<duration;t++){
  frame=Math.floor(t*fps/1000);
  if(active&&t===active.end){const {key,at,frame}=active;p.complete(key,frame,t,cost[key],{started:at});n[key]++;active=null}
  if(!active){const key=p.choose(t,frame,{handsOnly});if(key)active={key,at:t,frame,end:t+cost[key]}}
 }
 return {mode:handsOnly?'Solo manos':'Todos',cost_ms:cost,video_fuente_fps:fps,...Object.fromEntries(Object.entries(n).map(([k,v])=>[k+'_fps',Number((v/(duration/1000)).toFixed(2))]))};
}
console.log('SIMULACIÓN DE PLANIFICACIÓN, NO FPS MEDIDOS EN HONOR');
for(const costs of [{hands:18,body:45,face:35},{hands:40,body:90,face:75},{hands:330,body:330,face:330}])for(const fast of [false,true])console.log(JSON.stringify(simulate(costs,fast)));
