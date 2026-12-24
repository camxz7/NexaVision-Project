import assert from 'node:assert/strict';
import {filter,gesture,Movement} from './web/rules.mjs';
import fs from 'node:fs';
const dots=(n,x,y)=>Array.from({length:n},()=>[x,y,1]);
const hand=x=>({p:dots(21,x,.6),name:'Victory',score:.9});
const face=x=>{const f=dots(478,x,.42);f[33][0]-=.05;f[263][0]+=.05;f[152][1]+=.15;return f};
const sample=(x,h,f,b)=>filter({hands:h?[hand(x)]:[],face:f?face(x):[],body:b?dots(33,x,.5):[]});
const m=new Movement();
let t=0;
for(let i=0;i<1000;i++){
 const x=.3+.2*(i%2);
 const text=m.step(sample(x,true,i%3===0,i%5===0),t+=250);
 assert(!text.includes('Cabeza')&&!text.includes('Cuerpo'));
}
assert.equal(m.step(sample(.4,false,false,false),t+=250),'Sin seguimiento');
assert.equal(m.step(sample(.4,false,true,false),t+=250),'Sin cambio claro');
assert.equal(m.step(sample(.5,false,true,false),t+=250),'Cabeza a la derecha');
assert.equal(m.step(sample(.5,true,false,true),t+=250),'Sin cambio claro');
assert.equal(m.step(sample(.3,true,false,false),t+=250),'Mano a la izquierda');
assert.equal(m.step(sample(.4,false,false,true),t+=250),'Sin cambio claro');
let occluded=hand(.5);occluded.p[9][1]=.42;
assert.equal(filter({face:face(.5),hands:[occluded],body:[]}).face.length,0);
assert.equal(gesture({...hand(.4),score:.45}),'');
assert.equal(gesture({...hand(.4),p:[]}), '');
console.log('OK: 1000 transiciones sintéticas, cambios de detector, oclusión y baja confianza');
if(process.argv[2]){
 const rows=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
 const expected={rock:'Closed_Fist',paper:'Open_Palm',scissors:'Victory',none:''};
 const result={};
 for(const [group,path,hands] of rows){
  const prediction=hands.map(h=>gesture(h,true)).filter(Boolean)[0]||'';
  result[group]??=[0,0];result[group][Number(prediction!==expected[group])]++;
 }
 console.log('Aciertos y fallos de reserva',result);
}
