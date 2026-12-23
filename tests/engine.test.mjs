import test from 'node:test';
import assert from 'node:assert/strict';
import {review, MAX_INTERVAL_DAYS} from '../docs/engine.mjs';
test('review remains finite after repeated Easy ratings and Forgot resets it',()=>{
  let interval=1, ease=2.5;
  for(let i=0;i<100;i++){
    [interval,ease]=review(interval,ease,3);
    assert.ok(Number.isFinite(interval)&&interval<=MAX_INTERVAL_DAYS);
  }
  assert.equal(interval,MAX_INTERVAL_DAYS);
  assert.equal(review(interval,ease,0)[0],.5);
});