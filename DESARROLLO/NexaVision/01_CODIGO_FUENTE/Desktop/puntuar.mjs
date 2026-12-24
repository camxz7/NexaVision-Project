import {gesture} from './web/rules.mjs';
import fs from 'node:fs';
const rows=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse);
const results={};
for(const [label,path,h] of rows){
 const pred=h.map(x=>gesture(x,process.argv[3]==="ampliado")).filter(Boolean)[0]||'None';
 results[label]??={};results[label][pred]=(results[label][pred]||0)+1;
}
console.log(results);
