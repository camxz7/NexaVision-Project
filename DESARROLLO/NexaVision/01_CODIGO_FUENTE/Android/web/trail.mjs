// Optional visible trajectory of a single index fingertip. No handwriting or physical-distance inference.
export class FingerTrail{
 constructor(){this.gap=450;this.reset()}
 reset(){this.points=[]}
 push(hands,at){
  const p=hands.length===1?hands[0].p?.[8]:null;
  if(!p||!p.slice(0,3).every(Number.isFinite)||p[2]<.5||p[0]<0||p[0]>1||p[1]<0||p[1]>1){this.reset();return}
  const last=this.points.at(-1);
  if(last&&(at<=last.at||at-last.at>this.gap||Math.hypot(p[0]-last.x,p[1]-last.y)>.25))this.reset();
  this.points.push({x:p[0],y:p[1],at});this.trim(at)
 }
 trim(now){while(this.points.length&&(now-this.points[0].at>1000||this.points.length>32))this.points.shift();return this.points}
 draw(ctx,now,w,h){
  const a=this.trim(now);if(a.length<2)return;
  ctx.save();ctx.strokeStyle='#79e6d0';ctx.lineWidth=2.5;ctx.lineCap='round';ctx.beginPath();
  ctx.moveTo(a[0].x*w,a[0].y*h);for(const p of a.slice(1))ctx.lineTo(p.x*w,p.y*h);ctx.stroke();ctx.restore();
 }
}
