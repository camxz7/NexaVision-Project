import model from './rps.mjs';
// Las coordenadas se miden en la imagen, sin asignar identidad a la persona.
export const visible=p=>!!p && p.slice(0,3).every(Number.isFinite) && p[2]<=1 && p[2]>.5 && p[0]>=0 && p[0]<=1 && p[1]>=0 && p[1]<=1;
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
export function gesture(h,extended=false){
 const p=h.p;
 if(p.length!==21||!p.every(visible))return '';
 if(!extended)return h.score>=.75&&h.score<=1&&['Closed_Fist','Open_Palm','Pointing_Up','Thumb_Down','Thumb_Up','Victory','ILoveYou'].includes(h.name)?h.name:'';
 // Modelo específico de tres señales, con rechazo explícito de otras formas.
 const scale=dist(p[0],p[9])+dist(p[5],p[17]);
 if(scale<.001)return '';
 const x=[];
 for(let i=0;i<21;i++)for(let j=i+1;j<21;j++)x.push(dist(p[i],p[j])/scale);
 const scores=model.weights.map((w,k)=>w.reduce((v,a,j)=>v+a*x[j],model.bias[k]));
 const best=Math.max(...scores);
 const confidence=1/scores.reduce((sum,v)=>sum+Math.exp(v-best),0);
 return confidence>=.65?model.names[scores.indexOf(best)]:'';
}

export function validFace(f,hands){
 if(hands.some(h=>dist(h.p[0],h.p[9])>.23))return false;
 if(f.length<468 || ![1,33,263,13,152].every(i=>visible(f[i])))return false;
 const eyes=dist(f[33],f[263]);
 if(eyes<.025 || dist(f[13],f[152])<.12*eyes)return false;
 return !hands.some(h=>h.p.some(p=>visible(p)&&dist(p,f[1])<eyes*.86));
}
export function filter(r){
 const hands=r.hands.filter(h=>h.p.length===21&&[0,5,9,13,17].every(i=>visible(h.p[i])));
 const face=validFace(r.face,hands)?r.face:[];
 let body=r.body;
 const core=[11,12].every(i=>visible(body[i]));
 const lower=[23,24,25,26].filter(i=>visible(body[i])).length>=3;
 // Posture accepts its own head landmark: it must not depend on the face model.
 const closeHand=hands.some(h=>dist(h.p[0],h.p[9])>.17);
 if(!core||(!face.length&&!visible(body[0])&&(!lower||closeHand)))body=[];
 return {body,face,hands};
}
export {Movement} from './motion.mjs';
