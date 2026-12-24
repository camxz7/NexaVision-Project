import {test} from 'node:test';
import assert from 'node:assert/strict';
import {WorkerVision} from '../web/worker-client.mjs';
import {WorkerRecovery} from '../web/recovery.mjs';
test('silent Worker times out and the job is rejected',async()=>{
 const c=new WorkerVision(()=>({postMessage(){},terminate(){}}),async()=>({close(){}}));c.timeouts={first:30,next:10};
 await assert.rejects(c.run('hands',{},true,1),/agotado/);assert.equal(c.pending,null);c.close();
});
test('retries are bounded and reset only after stable inference',()=>{
 const r=new WorkerRecovery({log:()=>{},stable:3});
 assert.deepEqual([1,2,3].map(()=>r.failure('x').delay),[500,1500,4000]);assert.equal(r.failure('x').retry,false);
 r.success();r.success();assert.equal(r.failure('x').retry,false);r.success();r.success();r.success();assert.equal(r.failure('x').retry,true);
});
