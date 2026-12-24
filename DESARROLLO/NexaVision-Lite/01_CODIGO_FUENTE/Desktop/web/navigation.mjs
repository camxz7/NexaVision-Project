export const PANELS=Object.freeze(['inicio','modulos','ajustes','ayuda']);
// Independent of layout; invalid hashes cannot produce a blank screen.
export function panelOf(value){const key=String(value||'').replace(/^#/,'');return PANELS.includes(key)?key:'inicio'}
export function nextPanel(current,key){
 const at=PANELS.indexOf(panelOf(current));
 if(key==='Home')return PANELS[0];
 if(key==='End')return PANELS.at(-1);
 if(key==='ArrowRight'||key==='ArrowDown')return PANELS[(at+1)%PANELS.length];
 if(key==='ArrowLeft'||key==='ArrowUp')return PANELS[(at+PANELS.length-1)%PANELS.length];
 return null;
}
export function showPanel(current,lookup,links){
 current=panelOf(current);
 for(const key of PANELS)lookup(key).hidden=key!==current;
 for(const a of links){
  const selected=panelOf(a.dataset.panel)===current;
  if(selected)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');
 }
 return current;
}
