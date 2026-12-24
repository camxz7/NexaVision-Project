// El centro de la palma es menos sensible que un dedo a los cambios de gesto.
function palm(hand){
 const sum=[0,0];
 for(const i of [0,5,9,13,17]){
  sum[0]+=hand.p[i][0]/5;
  sum[1]+=hand.p[i][1]/5;
 }
 return sum;
}
const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
export class Movement {
 constructor(){this.reset()}
 reset(){this.history=[];this.label='';this.until=0;this.kind=''}
 step({hands,face,body},now){
  const kind=hands.length?'Mano':face.length?'Cabeza':body.length?'Cuerpo':'';
  if(!kind){this.reset();return 'Sin seguimiento'}
  const pts=hands.length?hands.map(palm).sort((a,b)=>a[0]-b[0]):face.length?[face[1]]:[body[11]];
  const last=this.history.at(-1);
  if(kind!==this.kind||!last||last.pts.length!==pts.length||now-last.time>900||now<=last.time){
   this.reset();this.kind=kind;
  }
  // No sumar pequeños desplazamientos indefinidamente ni cambiar de mano al cruzarse.
  this.history=this.history.filter(item=>now-item.time<=900);
  let best=0,label='';
  for(let i=0;i<pts.length;i++){
   const current=pts[i];
   for(let j=this.history.length-1;j>=0;j--){
    const sample=this.history[j],dt=now-sample.time;
    if(dt<90)continue;
    const base=sample.pts[i],d=distance(base,current);
    if(d>.38||pts.length===2&&distance(sample.pts[1-i],current)<=d)break;
    const dx=current[0]-base[0],dy=current[1]-base[1];
    const ax=Math.abs(dx),ay=Math.abs(dy);
    if(d<.034||d<=best||Math.max(ax,ay)<1.2*Math.min(ax,ay))continue;
    if(d<.065&&j===this.history.length-1)continue;
    best=d;
    label=kind+' '+(ax>ay?(dx>0?'a la derecha':'a la izquierda'):(dy>0?'hacia abajo':'hacia arriba'));
    break;
   }
  }
  if(label){
   this.label=label;this.until=now+420;
   // Reiniciar la referencia al confirmar permite percibir un cambio de sentido.
   this.history=[];
  }
  this.history.push({pts,time:now});
  return now<this.until?this.label:'Sin cambio claro';
 }
}
