// Deterministic 60 s simulation of scheduler + result expiry (simulated time, no camera).
export function simulate({RealtimePlan,Results},ms,{profile='normal-fluid',handsOnly=false}={}){
 const p=new RealtimePlan(profile),r=new Results(),keys=handsOnly?['hands']:['hands','body','face'];
 let job=null,frame=0,samples=0;const seen=Object.fromEntries(keys.map(k=>[k,0])),oldest={...seen};
 for(let t=0;t<60000;t+=16){
  frame++;
  if(job&&t>=job.end){p.complete(job.key,job.frame,t,ms,{started:job.at});r.put(job.key,[1],job.at,t);job=null}
  if(!job){const key=p.choose(t,frame,{handsOnly});if(key)job={key,frame,at:t,end:t+ms}}
  if(t>10000){samples++;for(const k of keys)if(r.get(k,t).length){seen[k]++;oldest[k]=Math.max(oldest[k],t-r.items[k].at)}}
 }
 return Object.fromEntries(keys.map(k=>[k,{visible:Math.round(1000*seen[k]/samples)/10,oldest:oldest[k]}]));
}
