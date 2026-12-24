// Keep the input small without enlarging already-small frames.
export function processingSize(sw, sh, crop, profile, fast=false) {
  const [, , w, h] = crop || [0,0,1,1];
  const limit = {economy:480,balanced:800,mobile:640,detail:1024}[profile] || 800;
  const cap = fast ? Math.min(limit,640) : limit;
  const scale = Math.min(1, cap / Math.max(sw*w, sh*h));
  return [Math.max(1,Math.round(sw*w*scale)),Math.max(1,Math.round(sh*h*scale))];
}
export function drawConnections(ctx, arr, links, visible, width, height, color, thin=false) {
  ctx.lineWidth=thin?1.3:2.5;ctx.strokeStyle=color;ctx.fillStyle=color;
  const ends=new Set();
  ctx.beginPath();
  for(const {start,end} of links){
    const a=arr[start],b=arr[end];
    if(!visible(a)||!visible(b))continue;
    ctx.moveTo(a[0]*width,a[1]*height);ctx.lineTo(b[0]*width,b[1]*height);
    if(!thin)ends.add(end);
  }
  ctx.stroke();
  if(ends.size){
    ctx.beginPath();
    for(const end of ends){const [x,y]=arr[end];ctx.moveTo(x*width+3.2,y*height);ctx.arc(x*width,y*height,3.2,0,2*Math.PI);}
    ctx.fill();
  }
}
export class PerformanceMeter {
  constructor(){this.reset()}
  reset(){this.count=0;this.first=null;this.published=null;this.total=0;this.latency=0;}
  sample(start,end){
    if(!Number.isFinite(start)||!Number.isFinite(end)||end<start)return null;
    this.first??=start;this.count++;this.total+=end-start;this.latency=end-start;
    if(this.published!==null&&end-this.published<500)return null;
    const elapsed=end-this.first;
    const fps=this.count>1&&elapsed>0?((this.count-1)*1000/elapsed).toFixed(1):'—';
    const result={fps,ms:Math.round(this.total/this.count)};
    this.published=end;this.first=start;this.count=1;this.total=this.latency;
    return result;
  }
}

// Coordinates inside the actual contain-fitted image; outside letterbox is ignored.
export function imagePoint(x,y,rect,iw,ih){
  if(!rect.width||!rect.height||!iw||!ih)return null;
  const scale=Math.min(rect.width/iw,rect.height/ih);
  const w=iw*scale,h=ih*scale;
  const a=(x-rect.left-(rect.width-w)/2)/w,b=(y-rect.top-(rect.height-h)/2)/h;
  return a<0||a>1||b<0||b>1?null:[a,b];
}
export function selection(a,b){
  if(!a||!b)return null;
  const w=Math.abs(a[0]-b[0]),h=Math.abs(a[1]-b[1]);
  return w>=.18&&h>=.18?[Math.min(a[0],b[0]),Math.min(a[1],b[1]),w,h]:null;
}
export class DetectorCadence{
  constructor(){this.clear()}
  clear(){this.entries=new Map()}
  get(key,now,interval,compute){
    const previous=this.entries.get(key);
    if(previous&&now>=previous.at&&now-previous.at<interval)return previous.value;
    const value=compute();this.entries.set(key,{at:now,value});return value;
  }
}
