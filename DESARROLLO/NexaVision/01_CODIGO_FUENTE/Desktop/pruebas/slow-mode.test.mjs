import {test} from 'node:test';
import assert from 'node:assert/strict';
import {SlowEngine,SlowModeBlocked,SLOW_LIMITS} from '../web/slow-mode.mjs';
function make(times,lite=false){
 let now=0,closed=0;const engine={run:async()=>{now+=times.shift();return {value:[],ms:1}},close(){closed++}};
 const s=new SlowEngine({lite,create:()=>engine,now:()=>now,log:()=>{}});
 return {s,run:()=>s.run('hands',{},true,now),now:()=>now,closed:()=>closed};
}
test('reduced resolution per edition',()=>{assert.equal(make([]).s.cap,256);assert.equal(make([],true).s.cap,224)});
test('frequency is limited and backs off with the blocking time',async()=>{
 const t=make([50,50,300]);await t.run();assert.equal(t.s.ready(499),false);assert.equal(t.s.ready(500),true);
 await t.run();const start=t.now();await t.run();assert.equal(t.s.ready(start+1199),false);assert.equal(t.s.ready(start+1200),true);
});
test('model loading is tolerated once',async()=>{await make([6000]).run()});
test('one very long block stops',async()=>{const t=make([100,SLOW_LIMITS.hardBlock+1]);await t.run();await assert.rejects(t.run(),SlowModeBlocked)});
test('three slow blocks in a row stop; a fast one resets the count',async()=>{
 const t=make([10,500,500,10,500,500,500]);for(let i=0;i<6;i++)await t.run();await assert.rejects(t.run(),SlowModeBlocked);
});
test('close releases the models',()=>{const t=make([]);t.s.close();assert.equal(t.closed(),1)});
