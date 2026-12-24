import {test} from 'node:test';
import assert from 'node:assert/strict';
import {fingers,arms,body} from '../web/anatomia.mjs';
const pt=(x=.5,y=.5,v=1)=>[x,y,v];
const hand=()=>({p:Array.from({length:21},(_,i)=>pt(.3,.8-i*.025))});
const digits=h=>fingers([h],600,600)[0];
test('Dedos 1 · sin mano',()=>assert.deepEqual(fingers([],800,600),[]));
test('Dedos 2 · orden y nombres',()=>assert.deepEqual(digits(hand()).map(x=>x.name),['Pulgar','Índice','Medio','Anular','Meñique']));
test('Dedos 3 · dos manos',()=>assert.equal(fingers([hand(),hand()],600,600)[1][4].id,'B5'));
test('Dedos 4 · índice recto',()=>assert.equal(digits(hand())[1].label,'recto'));
test('Dedos 5 · punta fuera',()=>{const h=hand();h.p[8]=pt(-1);assert.equal(digits(h)[1].label,'sin datos')});
test('Dedos 6 · índice flexionado',()=>{const h=hand();h.p[8]=pt(.5,.65);assert.equal(digits(h)[1].label,'flexionado')});
const arm=()=>{const p=[];p[11]=pt(.2,.3);p[13]=pt(.5,.3);p[15]=pt(.5,.7);return p};
const left=p=>arms(p,800,400)[0];
test('Brazos 1 · sin postura',()=>assert.equal(left([]).angle,null));
test('Brazos 2 · codo a 90 grados',()=>assert.equal(left(arm()).angle,90));
test('Brazos 3 · extendido',()=>{const p=arm();p[15]=pt(.8,.3);assert.equal(left(p).angle,180)});
test('Brazos 4 · muñeca oculta',()=>{const p=arm();p[15][2]=.3;assert.equal(left(p).label,'sin datos')});
test('Brazos 5 · un solo brazo',()=>assert.equal(arms(arm(),800,600)[1].angle,null));
test('Brazos 6 · puntos superpuestos',()=>{const p=arm();p[13]=p[11];assert.equal(left(p).angle,null)});
const pose=()=>Array.from({length:33},()=>pt());
test('Cuerpo 1 · sin datos',()=>assert.ok(body([]).every(r=>r.label==='sin datos')));
test('Cuerpo 2 · nariz',()=>assert.equal(body(pose())[0].label,'visible'));
test('Cuerpo 3 · caderas visibles',()=>assert.equal(body(pose()).find(r=>r.name==='Caderas').label,'ambos lados'));
test('Cuerpo 4 · rodilla derecha oculta',()=>{const p=pose();p[26][2]=0;assert.equal(body(p).find(r=>r.name==='Rodillas').label,'lado izq.')});
test('Cuerpo 5 · tobillo fuera',()=>{const p=pose();p[27][1]=1.1;assert.equal(body(p).find(r=>r.name==='Tobillos').label,'lado der.')});
test('Cuerpo 6 · sin pies',()=>assert.equal(body(pose().slice(0,31)).find(r=>r.name==='Pies').label,'sin datos'));
import {locate} from '../web/anatomia.mjs';
for(const [i,[x,y]] of [[4,4],[796,4],[4,524],[796,524],[600,516],[400,260]].entries()){
 test('Etiquetas '+(i+1)+' · límites y solapamiento',()=>{
  const used=[];
  for(let n=0;n<3;n++){
   const {left,top}=locate(x,y,36,24,800,530,used);
   assert(left>=0&&top>=0&&left+36<=800&&top+24<=530);
   assert(Math.abs(top-y)<100);
   assert(!used.some(([a,b])=>Math.abs(a-left)<36&&Math.abs(b-top)<24));
   used.push([left,top,36,24]);
  }
 });
}
