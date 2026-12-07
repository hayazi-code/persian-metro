/* Optional map legend; export temporarily disabled. */
window.MetroMapExport=function({map,vp,relayout,notice,withView}){
 const ns='http://www.w3.org/2000/svg',legendBox={x:1747,y:108,r:2350,b:640};
 const parts=[];
 const inv=map.getCTM()?.inverse();
 function bounds(n){try{const b=n.getBBox(),t=inv.multiply(n.getCTM()),pts=[[b.x,b.y],[b.x+b.width,b.y],[b.x,b.y+b.height],[b.x+b.width,b.y+b.height]].map(([x,y])=>[t.a*x+t.c*y+t.e,t.b*x+t.d*y+t.f]);return {x:Math.min(...pts.map(p=>p[0])),y:Math.min(...pts.map(p=>p[1])),r:Math.max(...pts.map(p=>p[0])),b:Math.max(...pts.map(p=>p[1]))}}catch{return null}}
 // Mark independent legend objects using the original legend panel's exact map bounds.
 function scan(n){if(['defs','style','metadata','title','desc','namedview'].includes(n.localName))return;
  if(n.id==='legend-reading-surface'||n.id==='persian-service-legend'||n.getAttribute('data-kind')==='furniture'){mark(n);return}
  if(!inv)return;
  const b=bounds(n);if(!b)return;
  const q=legendBox;
  if(b.r<q.x-2||b.x>q.r+2||b.b<q.y-2||b.y>q.b+2)return;
  if(b.x>=q.x-2&&b.y>=q.y-2&&b.r<=q.r+2&&b.b<=q.b+2&&(b.r>b.x||b.b>b.y)){mark(n);return}
  if(n.localName==='g'||n.localName==='svg')for(const child of n.children)scan(child)
 }
 function mark(n){n.classList.add('metro-legend-part');parts.push(n)}
 for(const n of map.children)scan(n);
 let show=false;try{show=localStorage.getItem('metro-map-legend')==='1'}catch{}
 const controls=document.createElement('div');controls.id='map-output-tools';
 controls.innerHTML='<button id="map-legend-toggle" type="button" aria-label="نمایش راهنمای نقشه" title="راهنمای نقشه"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.7"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 8h2m-2 4h2m-2 4h2m3-8h5m-5 4h5m-5 4h5"/></svg></button>';
 const legendButton=controls.querySelector('#map-legend-toggle');
 // Use the existing flex stack: all four buttons share the same size, gap,
 // left edge, safe-area offset, and fullscreen visibility rules.
 vp.querySelector('.zoom-controls').prepend(legendButton);
 function legend(on,save=true){map.classList.toggle('metro-legend-off',!on);legendButton.setAttribute('aria-pressed',String(on));legendButton.classList.toggle('active',on);legendButton.setAttribute('aria-label',on?'پنهان کردن راهنمای نقشه':'نمایش راهنمای نقشه');if(save){show=on;try{localStorage.setItem('metro-map-legend',on?'1':'0')}catch{}relayout?.()}}
 legend(show);legendButton.onclick=()=>legend(!show);
};
