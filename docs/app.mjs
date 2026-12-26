import {updateMastery,difficulty,review,replayAnswers} from './engine.mjs';
let p=.3,interval=1,ease=2.5,seq=[],total=0,correctCount=0;const $=id=>document.getElementById(id);
function render(){ $('performance').textContent=total?correctCount+' correct of '+total+' observations ('+(100*correctCount/total).toFixed(0)+'% correct).':'No observations yet.'; $('mastery').textContent=(p*100).toFixed(1)+'%';$('masterybar').value=p*100;$('difficulty').textContent='Suggested difficulty: '+(difficulty(p)*100).toFixed(1)+'%';$('history').replaceChildren(...seq.map(v=>{const li=document.createElement('li');li.textContent=v;return li}));$('interval').textContent=interval.toFixed(2)+' days';$('ease').textContent='Ease factor '+ease.toFixed(2);}
function observe(correct){total++;if(correct)correctCount++;p=updateMastery(p,correct);seq.push((correct?'Correct':'Incorrect')+' → '+(p*100).toFixed(1)+'%');if(seq.length>12)seq.shift();render();}
$('correct').onclick=()=>observe(true);$('incorrect').onclick=()=>observe(false);$('reset').onclick=()=>{p=.3;seq=[];total=0;correctCount=0;$('sequenceError').textContent='';render()};
$('replay').onclick=()=>{
  try {
    const result=replayAnswers($('answers').value);
    p=result.at(-1).mastery;total=result.length;correctCount=result.filter(r=>r.correct).length;
    seq=result.slice(-12).map(r=>(r.correct?'Correct':'Incorrect')+' → '+(r.mastery*100).toFixed(1)+'%');
    $('sequenceError').textContent='';render();
  }catch(error){$('sequenceError').textContent=error.message;}
};
$('preset').onclick=()=>{$('answers').value='C I I C C C I C';$('replay').click()};document.querySelectorAll('[data-rating]').forEach(b=>b.onclick=()=>{[interval,ease]=review(interval,ease,Number(b.dataset.rating));$('review').textContent='Next review in '+interval.toFixed(2)+' days';render()});$('resetReview').onclick=()=>{interval=1;ease=2.5;$('review').textContent='Reset';render()};render();
