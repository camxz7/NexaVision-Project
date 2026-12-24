import {facial,palms} from './vision-extra.mjs';
import {visible} from './rules.mjs';
const names=['Pulgar','Índice','Medio','Anular','Meñique'];
const ok=p=>visible(p)&&p[2]>=.65;
function angle(a,b,c,w,h){
 if(![a,b,c].every(ok))return null;
 const ax=(a[0]-b[0])*w,ay=(a[1]-b[1])*h;
 const bx=(c[0]-b[0])*w,by=(c[1]-b[1])*h;
 if(Math.min(Math.hypot(ax,ay),Math.hypot(bx,by))<3)return null;
 return Math.round(Math.atan2(Math.abs(ax*by-ay*bx),ax*bx+ay*by)*180/Math.PI);
}
export function fingers(hands,w,h){
 return hands.slice(0,2).map(({p},n)=>names.map((name,i)=>{
  const t=4*(i+1), k=i===0?3:t-2;
  const a=ok(p[t])?angle(p[k-1],p[k],p[t],w,h):null;
  const label=a===null?'sin datos':a>=155?'recto':a<=115?'flexionado':'parcial';
  return {name,id:(n?'B':'A')+(i+1),p:a===null?null:p[t],label};
 }));
}
export function arms(p,w,h){
 return [0,1].map(i=>{
  const shoulder=p[11+i],elbow=p[13+i],wrist=p[15+i];
  const a=angle(shoulder,elbow,wrist,w,h);
  const marks=[shoulder,elbow,wrist].map((pt,k)=>({p:ok(pt)?pt:null,id:['H','C','M'][k]+(i?'D':'I')}));
  return {name:i?'Derecho':'Izquierdo',marks,angle:a,label:a===null?'sin datos':a+'° · '+(a>=155?'extendido':a<115?'flexionado':'parcial')};
 });
}
export function body(p){
 return [['Nariz',0,'N'],['Hombros',11,'H'],['Codos',13,'C'],['Muñecas',15,'M'],['Caderas',23,'Ca'],['Rodillas',25,'R'],['Tobillos',27,'T'],['Talones',29,'Ta'],['Pies',31,'P']].map(([name,k,id])=>{
  const pair=k?[p[k],p[k+1]]:[p[0]];
  const marks=pair.map((pt,i)=>({id:id+(k?(i?'D':'I'):''),p:ok(pt)?pt:null}));
  const count=marks.filter(m=>m.p).length;
  return {name,marks,label:!count?'sin datos':!k?'visible':count===2?'ambos lados':marks[0].p?'lado izq.':'lado der.'};
 });
}
export function locate(x,y,tw,th,w,h,used){
 const fit=(value,max)=>Math.min(Math.max(0,max),Math.max(0,value));
 let best=null;
 for(const dx of [5,-tw-5,tw+9,-tw*2-9]){
  for(const dy of [-th-4,4,-2*th-8,th+8,-3*th-12,2*th+12]){
   const left=fit(x+dx,w-tw),top=fit(y+dy,h-th);
   let hits=0;for(const [a,b,c,d] of used)if(left<a+c+2&&a<left+tw+2&&top<b+d+2&&b<top+th+2)hits++;
   const cost=hits*500+Math.hypot(left+tw/2-x,top+th/2-y);
   if(!best||cost<best.cost)best={left,top,cost};
  }
 }
 return best;
}
export function display(ctx,ordered,pose,face=[]){
 const el=id=>document.getElementById(id);
 const w=ctx.canvas.width,h=ctx.canvas.height;
 const notes=[],used=[];
 function tag(m,color){
  if(!m.p)return;
  const x=m.p[0]*w,y=m.p[1]*h;
  const font=Math.max(12,Math.round(w/49));
  ctx.font='bold '+font+'px monospace';
  const tw=ctx.measureText(m.id).width+10,th=font+6;
  const {left,top}=locate(x,y,tw,th,w,h,used);
  used.push([left,top,tw,th]);
  ctx.strokeStyle=color;ctx.lineWidth=1.4;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(left,top+th/2);ctx.stroke();
  ctx.fillStyle=color;ctx.beginPath();ctx.arc(x,y,4,0,2*Math.PI);ctx.fill();
  ctx.fillStyle='#09101a';ctx.fillRect(left,top,tw,th);ctx.fillStyle=color;ctx.fillText(m.id,left+5,top+font+1);
 }
 ctx.save();
 for(const [id,compute,color] of [['facial',()=>facial(face,w,h),'#ffcf66'],['palmas',()=>palms(ordered),'#a6c8ff']]){
 if(el(id)?.checked){const rows=compute();notes.push(rows.length?rows.map(r=>r.name+' · '+r.label).join('    '):'Palmas · sin datos');rows.forEach((r,i)=>tag({id:r.name,p:r.p},color));}
 }
 if(el('dedos').checked){
  const rows=fingers(ordered,w,h);
  if(!rows.length)notes.push('Dedos · sin datos');
  rows.forEach((hand,i)=>{
   hand.forEach(m=>tag(m,i?'#a6c8ff':'#ff91aa'));
   notes.push(hand.map(m=>m.id+' '+m.name+' · '+m.label).join('     '));
  });
 }
 if(el('brazos').checked){
  const rows=arms(pose,w,h);
  rows.forEach(r=>r.marks.forEach(m=>tag(m,'#70ffe0')));
  notes.push('Brazos    '+rows.map(r=>r.name+' · '+r.label).join('     ')+'     H hombro · C codo · M muñeca');
 }
 if(el('cuerpo').checked){
  const rows=body(pose);
  rows.forEach(r=>r.marks.forEach(m=>tag(m,'#ffd27a')));
  notes.push(rows.map(r=>r.marks[0].id.replace(/I$/,'')+' '+r.name+' · '+r.label).join('     '));
 }
 ctx.restore();
 const box=el('detalle'),text=notes.join('\n');
 box.hidden=!text;
 if(box.textContent!==text)box.textContent=text;
}
