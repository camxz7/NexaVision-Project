import {test} from 'node:test';
import assert from 'node:assert/strict';
import {FingerTrail} from '../web/trail.mjs';
const hand=x=>[{p:Array.from({length:21},()=>[x,.5,1])}];
test('default gap still cuts the trail after 450 ms',()=>{const t=new FingerTrail();t.push(hand(.3),1);t.push(hand(.35),601);assert.equal(t.points.length,1)});
test('a wider gap keeps the trail with slow inference',()=>{const t=new FingerTrail();t.gap=900;t.push(hand(.3),1);t.push(hand(.35),601);assert.equal(t.points.length,2)});
