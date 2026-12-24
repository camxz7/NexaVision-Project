import {test} from 'node:test';
import assert from 'node:assert/strict';
import * as realtime from '../web/realtime.mjs';
import {filter} from '../web/rules.mjs';
import {GestureConfirmation} from '../web/confirmation.mjs';
import {EDITION} from '../web/edition.mjs';
import {simulate} from './slow-sim.mjs';
const options=EDITION.lite?{profile:'lite-fluid',handsOnly:true}:{};
for(const ms of [60,160,200,300,500])test(`results stay visible and bounded with ${ms} ms inference`,()=>{
 for(const [key,x] of Object.entries(simulate(realtime,ms,options))){
  assert.equal(x.visible,100,key);assert.ok(x.oldest<=realtime.RESULT_AGE[key][1],key);
 }
});
test('results still expire when inference stops',()=>{
 const r=new realtime.Results();r.put('hands',[1],0,500);r.put('body',[1],0,500);
 assert.deepEqual(r.get('hands',2001),[]);assert.deepEqual(r.get('body',4001),[]);
});
test('an empty new result replaces the old one at once',()=>{
 const r=new realtime.Results();r.put('hands',[1],0,500);r.put('hands',[],500,1000);assert.deepEqual(r.get('hands',1000),[]);
});
const point=(x,y,v=1)=>[x,y,v];
const upper=()=>{const b=Array.from({length:33},()=>point(.5,.5,0));b[0]=point(.5,.2);b[11]=point(.4,.4);b[12]=point(.6,.4);return b};
test('posture does not require a face result',()=>assert.equal(filter({hands:[],face:[],body:upper()}).body.length,33));
test('posture without head, face or legs is still rejected',()=>{const b=upper();b[0][2]=0;assert.deepEqual(filter({hands:[],face:[],body:b}).body,[])});
test('gestures can be confirmed with 1000 ms between samples when the window allows it',()=>{
 const hand={p:[[.3,.4,1]]},c=new GestureConfirmation(2);
 c.observe([hand],['Victory'],0,1);c.observe([hand],['Victory'],1000,2);assert.deepEqual(c.read([hand],['Victory'],1000),['']);
 c.clear();c.window=1875;c.observe([hand],['Victory'],0,3);c.observe([hand],['Victory'],1000,4);assert.deepEqual(c.read([hand],['Victory'],1000),['Victory']);
});
