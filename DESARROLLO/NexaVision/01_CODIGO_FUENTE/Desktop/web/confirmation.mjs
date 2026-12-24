// Re-rendering a cached frame must never turn an unconfirmed gesture into a positive one.
export class GestureConfirmation{
 constructor(required=3){this.required=required;this.window=650;this.clear()}
 clear(){this.items=[];this.at=-Infinity;this.sample=null}
 observe(hands,names,now,sample){
  if(sample===this.sample)return;
  const previous=this.items,continuous=hands.length===previous.length&&now>=this.at&&now-this.at<=this.window;
  this.items=hands.map((hand,i)=>{
   const [x,y]=hand.p[0],name=names[i]||'',old=previous[i];
   const same=continuous&&name&&old.name===name&&Math.hypot(x-old.x,y-old.y)<=.18;
   return {x,y,name,count:name?(same?old.count+1:1):0};
  });
  this.at=now;this.sample=sample;
 }
 read(hands,names,now,still=false){
  if(still)return names;
  if(hands.length!==this.items.length||now-this.at>this.window||now<this.at)return names.map(()=>'');
  return names.map((name,i)=>{
   const old=this.items[i],p=hands[i].p[0];
   return name&&name===old.name&&old.count>=this.required&&Math.hypot(p[0]-old.x,p[1]-old.y)<=.18?name:'';
  });
 }
}
