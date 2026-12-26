import test from 'node:test';
import assert from 'node:assert/strict';
import {review, MAX_INTERVAL_DAYS,replayAnswers,updateMastery} from '../docs/engine.mjs';
test('review remains finite after repeated Easy ratings and Forgot resets it',()=>{
  let interval=1, ease=2.5;
  for(let i=0;i<100;i++){
    [interval,ease]=review(interval,ease,3);
    assert.ok(Number.isFinite(interval)&&interval<=MAX_INTERVAL_DAYS);
  }
  assert.equal(interval,MAX_INTERVAL_DAYS);
  assert.equal(review(interval,ease,0)[0],.5);
});
test('session replay matches single responses and handles valid mixed syntax',()=>{
 const results=replayAnswers('C, I c i C');
 let expected=.3;
 for(const item of results){expected=updateMastery(expected,item.correct);assert.equal(item.mastery,expected)}
 assert.equal(results.filter(r=>r.correct).length,3);
 assert.ok(replayAnswers(Array(100).fill('C').join(' ')).at(-1).mastery<=.9999);
 for(const invalid of ['','X','C 1','C,I,',Array(101).fill('I').join(' ')])assert.throws(()=>replayAnswers(invalid),TypeError);
});
