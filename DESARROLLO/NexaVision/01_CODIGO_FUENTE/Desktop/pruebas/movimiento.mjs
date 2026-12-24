import assert from 'node:assert/strict';
import {Movement} from '../web/motion.mjs';
let total=0;
const input=(x,y)=>({hands:[{p:Array.from({length:21},()=>[x,y,1])}],face:[],body:[]});
for(const interval of [33,50,67,85,125,170,240,330]){
 for(const [vx,vy,direction] of [[1,0,'derecha'],[-1,0,'izquierda'],[0,1,'abajo'],[0,-1,'arriba'],[0,0,'quieta']]){
  for(const speed of [.07,.1,.15,.2,.26]){
   const tracker=new Movement(),out=[];
   for(let t=0;t<=1450;t+=interval){
    const shift=speed*t/1000;
    const label=tracker.step(input(.5+vx*shift+.002*Math.sin(t),.5+vy*shift+.003*Math.cos(t)),t);
    if(label.startsWith('Mano'))out.push(label);
   }
   assert(direction==='quieta'?out.length===0:out.length>0&&out.every(l=>l.includes(direction)),JSON.stringify({interval,direction,speed,out}));
   total++;
  }
 }
}
console.log('OK',total,'trayectorias simuladas');
