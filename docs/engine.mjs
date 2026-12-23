export function clamp(p){return Math.max(.0001,Math.min(.9999,p))}
export function updateMastery(prior,correct){prior=clamp(prior);let n=prior*(correct ? .9 : .1);let d=n+(1-prior)*(correct ? .2 : .8);let post=d>0?n/d:prior;return clamp(post+(1-post)*.15)}
export function difficulty(p){return clamp(p+.1)}
export const MAX_INTERVAL_DAYS=3650;
export function review(interval,ease,rating){ease=Math.max(1.3,ease);interval=Math.max(.25,interval);if(rating<=0){interval=.5;ease=Math.max(1.3,ease-.2)}else if(rating===1){interval=Math.max(1,interval*1.2);ease=Math.max(1.3,ease-.05)}else if(rating===2){interval=Math.max(1,interval*ease)}else{interval=Math.max(2,interval*ease*1.3);ease=Math.min(3,ease+.05)}return[Math.min(MAX_INTERVAL_DAYS,interval),ease]}
