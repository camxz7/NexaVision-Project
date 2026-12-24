const $=id=>document.getElementById(id);
const token=document.querySelector('meta[name=session]').content;
let version=0,timer,request,readings=[],unit='',seq=-1;
function chart(){
 const ctx=$('grafico').getContext('2d');
 ctx.clearRect(0,0,900,170);
 ctx.strokeStyle='#27354b';ctx.lineWidth=1;
 for(let y=10;y<=160;y+=30){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(900,y);ctx.stroke()}
 let connected=false;ctx.lineWidth=3;ctx.strokeStyle='#68e6c7';ctx.beginPath();
 readings.forEach((v,i)=>{
  if(v===null){connected=false;return}
  const x=5+i*15,y=160-150*(unit==='%'?v/100:(v+127)/127);
  if(connected)ctx.lineTo(x,y);else{ctx.moveTo(x,y);ctx.lineTo(x+1,y)}connected=true;
 });ctx.stroke();
 const a=readings.filter(Number.isFinite);
 $('rango').textContent=a.length?a.length+' lecturas · Mín. '+Math.min(...a)+' '+unit+' · Máx. '+Math.max(...a)+' '+unit:'Sin muestras';
}
function stop(){
 version++;clearTimeout(timer);request?.abort();seq=-1;readings=[];unit='';
 $('modo').textContent='EN PAUSA';$('modo').className='';
 $('estado').textContent='Medición detenida';$('stop').disabled=true;
 for(const key of ['valor','csi','ble'])$(key).textContent='—';
 chart();
}
function start(mode){
 stop();const id=version, demo=mode==='demo';let step=0;
 $('modo').textContent=demo?'SIMULACIÓN':'LOCAL';
 $('modo').className=demo?'sim':'';
 $('estado').textContent='Leyendo…';$('stop').disabled=false;
 async function tick(){
  if(id!==version)return;
  request=new AbortController();
  const controller=request,expiry=setTimeout(()=>controller.abort(),7000);
  try{
   const res=await fetch(demo?'/demo':'/muestra',{headers:{'X-Puente':token,'X-Step':String(step++)},signal:controller.signal});
   if(!res.ok)throw Error();
   const d=await res.json();
   if(id!==version)return;
   if(d.mode!==mode||!d.wifi)throw Error();
   const s=d.wifi;
   if(s.value!==null&&(!Number.isFinite(s.value)||!['%','dBm'].includes(s.unit)))throw Error();
   if(s.unit&&unit&&s.unit!==unit)readings=[];
   unit=s.unit||unit;
   if(seq!==s.seq){seq=s.seq;readings.push(s.value);readings=readings.slice(-60)}
   $('valor').textContent=s.value===null?'—':s.value+' '+unit;
   $('estado').textContent=s.state;$('csi').textContent=d.csi;$('ble').textContent=d.ble;
  }catch(e){
   if(id!==version)return;
   for(const k of ['valor','csi','ble'])$(k).textContent='—';
   $('estado').textContent='Sin respuesta. Reintentando…';readings.push(null);readings=readings.slice(-60);
  }finally{clearTimeout(expiry)}
  if(id===version){chart();timer=setTimeout(tick,demo?400:1100)}
 }
 tick();
}
$('real').onclick=()=>start('local');$('demo').onclick=()=>start('demo');$('stop').onclick=stop;
window.addEventListener('pagehide',stop);chart();
