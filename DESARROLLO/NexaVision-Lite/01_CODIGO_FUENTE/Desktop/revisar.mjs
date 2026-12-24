import readline from 'node:readline';
import {filter, Movement,gesture} from './web/rules.mjs';
const stream=readline.createInterface({input:process.stdin});
const tracker=new Movement();
let total=0,raw=0,faces=0,head=0,body=0,bodyFiltered=0,t=0;
let summary={};
for await(const line of stream){
 const [group,id,data]=JSON.parse(line);
 const r=filter(data);
 const label=tracker.step(r,t);
 t+=250;
 total++;
 if(data.face.length)raw++;
 if(data.body.length)body++;
 if(r.body.length)bodyFiltered++;
 if(r.face.length){faces++;console.log("Revisar rostro",group,id)}
 if(label.startsWith('Cabeza'))head++;
 const name=r.hands.map(h=>gesture(h,true)).filter(Boolean)[0]||'None';
 summary[group]??={};
 summary[group][name]=(summary[group][name]||0)+1;
}
console.log({total,raw,faces,head,body,bodyFiltered,summary});
