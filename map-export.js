/* Map legend and client-side export. No network upload or location capture. */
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
 controls.innerHTML='<button id="map-legend-toggle" type="button" aria-label="نمایش راهنمای نقشه" title="راهنمای نقشه"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.7"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 8h2m-2 4h2m-2 4h2m3-8h5m-5 4h5m-5 4h5"/></svg></button><button id="map-export-open" type="button" aria-label="خروجی تصویر و پوستر" title="خروجی تصویر و پوستر"><svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/></svg></button>';
 vp.append(controls);
 const legendButton=controls.querySelector('#map-legend-toggle');
 function legend(on,save=true){map.classList.toggle('metro-legend-off',!on);legendButton.setAttribute('aria-pressed',String(on));legendButton.setAttribute('aria-label',on?'پنهان کردن راهنمای نقشه':'نمایش راهنمای نقشه');if(save){show=on;try{localStorage.setItem('metro-map-legend',on?'1':'0')}catch{}relayout?.()}}
 legend(show);legendButton.onclick=()=>legend(!show);
 const panel=document.createElement('section');panel.id='map-export-panel';panel.hidden=true;panel.setAttribute('role','dialog');panel.setAttribute('aria-label','خروجی نقشه');
 panel.innerHTML='<div class="export-head"><h2>خروجی نقشه</h2><button type="button" id="map-export-close" aria-label="بستن">×</button></div><label for="map-export-view">محدودهٔ نقشه</label><select id="map-export-view"><option value="current">نمای کنونی</option><option value="all">نمای کلی شهر</option></select><label for="map-export-style">نوع خروجی</label><select id="map-export-style"><option value="image">تصویر نقشه</option><option value="poster">پوستر با عنوان و حاشیه</option></select><label for="map-export-format">قالب پرونده</label><select id="map-export-format"><option value="png">تصویر با کیفیت بالا</option><option value="jpg">تصویر کم‌حجم</option><option value="pdf">پروندهٔ قابل چاپ</option></select><label class="export-check"><input id="map-export-legend" type="checkbox">نمایش راهنمای نقشه در خروجی</label><p class="export-note">فقط نقشه، بدون دکمه‌ها و موقعیت شخصی. خط انتخاب‌شده و سبک دیداری حفظ می‌شوند.</p><button id="map-export-save" type="button">ذخیرهٔ خروجی</button><p id="map-export-status" role="status"></p>';
 vp.append(panel);const $=id=>panel.querySelector('#'+id),open=controls.querySelector('#map-export-open');
 function close(){panel.hidden=true;open.focus()}
 open.onclick=()=>{panel.hidden=false;$('map-export-legend').checked=show;$('map-export-view').focus()};
 $('map-export-close').onclick=close;panel.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();close()}});
 const enc=new TextEncoder();
 // A standards-compliant one-page PDF with high-resolution JPEG image.
 function pdf(jpeg,w,h){
  const pageW=w>=h?842:595,pageH=w>=h?595:842,scale=Math.min(pageW/w,pageH/h),dw=w*scale,dh=h*scale;
  const stream='q\n'+dw.toFixed(3)+' 0 0 '+dh.toFixed(3)+' '+((pageW-dw)/2).toFixed(3)+' '+((pageH-dh)/2).toFixed(3)+' cm\n/Im0 Do\nQ\n';
  const chunks=[],offsets=[0];let size=0;const put=v=>{const a=typeof v==='string'?enc.encode(v):v;chunks.push(a);size+=a.length};
  put('%PDF-1.4\n');function obj(i,body){offsets[i]=size;put(i+' 0 obj\n');put(body);put('\nendobj\n')}
  obj(1,'<< /Type /Catalog /Pages 2 0 R >>');obj(2,'<< /Type /Pages /Kids [3 0 R] /Count 1 >>');
  obj(3,'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 '+pageW+' '+pageH+'] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>');
  offsets[4]=size;put('4 0 obj\n<< /Type /XObject /Subtype /Image /Width '+w+' /Height '+h+' /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length '+jpeg.length+' >>\nstream\n');put(jpeg);put('\nendstream\nendobj\n');
  obj(5,'<< /Length '+enc.encode(stream).length+' >>\nstream\n'+stream+'endstream');
  const xref=size;put('xref\n0 6\n0000000000 65535 f \n');for(let i=1;i<=5;i++)put(String(offsets[i]).padStart(10,'0')+' 00000 n \n');put('trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n'+xref+'\n%%EOF\n');return new Blob(chunks,{type:'application/pdf'});
 }
 const toBlob=(canvas,type,q)=>new Promise((res,rej)=>canvas.toBlob(b=>b?res(b):rej(Error('encode')),type,q));
 const properties=['fill','fill-opacity','fill-rule','stroke','stroke-opacity','stroke-width','stroke-dasharray','stroke-dashoffset','stroke-linejoin','stroke-linecap','opacity','visibility','display','font-family','font-size','font-weight','text-anchor','paint-order','filter','vector-effect'];
 function snapshot(box,withLegend){
  legend(withLegend,false);
  try{
   const copy=map.cloneNode(true),orig=[map,...map.querySelectorAll('*')],nodes=[copy,...copy.querySelectorAll('*')];
   for(let i=0;i<orig.length;i++){const a=orig[i],b=nodes[i];if(!b||!b.style||a.closest('defs'))continue;const st=getComputedStyle(a);for(const k of properties){const v=st.getPropertyValue(k);if(v)b.style.setProperty(k,v.replace(/url\(["']?[^)]*#([^)'"\s]+)["']?\)/g,'url(#$1)'),'important')}}
   // Keep the SVG's own clip paths and vector text; remove hit areas and private state.
   for(const n of copy.querySelectorAll('.hit,script,foreignObject'))n.remove();
   copy.setAttribute('xmlns',ns);copy.setAttribute('viewBox',box.join(' '));copy.removeAttribute('tabindex');copy.style.removeProperty('display');
   const ratio=box[2]/box[3],w=Math.round(ratio>=1?3200:3200*ratio),h=Math.round(ratio>=1?3200/ratio:3200);
   copy.setAttribute('width',String(w));copy.setAttribute('height',String(h));copy.style.setProperty('width',w+'px','important');copy.style.setProperty('height',h+'px','important');copy.setAttribute('preserveAspectRatio','xMidYMid meet');
   return {svg:new XMLSerializer().serializeToString(copy),w,h};
  }finally{legend(show,false)}
 }
 async function raster(snap,poster){
  const url=URL.createObjectURL(new Blob([snap.svg],{type:'image/svg+xml;charset=utf-8'}));try{
   const img=new Image();await new Promise((res,rej)=>{img.onload=res;img.onerror=()=>rej(Error('render'));img.src=url});
   const margin=poster?100:0,heading=poster?210:0,foot=poster?72:0,canvas=document.createElement('canvas');canvas.width=snap.w+2*margin;canvas.height=snap.h+2*margin+heading+foot;const g=canvas.getContext('2d');
   const theme=getComputedStyle(document.body),ink=theme.getPropertyValue('--ink').trim()||'#183832',paper=theme.getPropertyValue('--panel').trim()||'#fffaf0',gold=theme.getPropertyValue('--gold').trim()||'#d6bd86';
   g.fillStyle=poster?paper:getComputedStyle(vp).backgroundColor;g.fillRect(0,0,canvas.width,canvas.height);
   g.drawImage(img,margin,margin+heading,snap.w,snap.h);
   if(poster){g.fillStyle=ink;g.direction='rtl';g.textAlign='center';g.font='400 76px "Noto Nastaliq Urdu", Estedad, serif';g.fillText('متروی نیویورک',canvas.width/2,margin+100,canvas.width-2*margin);g.font='400 29px Estedad, sans-serif';g.fillText('نقشهٔ خطوط مترو · روایتی فارسی از شهر',canvas.width/2,margin+163,canvas.width-2*margin);g.strokeStyle=gold;g.lineWidth=3;g.strokeRect(margin/2,margin/2,canvas.width-margin,canvas.height-margin);g.font='400 22px Estedad, sans-serif';g.fillText('طرح مستقل · بر پایهٔ نقشهٔ متروی نیویورک',canvas.width/2,canvas.height-margin/2-15,canvas.width-2*margin)}
   return canvas;
  }finally{URL.revokeObjectURL(url)}
 }
 $('map-export-save').onclick=async()=>{
  const button=$('map-export-save'),status=$('map-export-status');if(button.disabled)return;button.disabled=true;status.textContent='آماده‌سازی خروجی…';
  try{await document.fonts?.ready;const box=$('map-export-view').value==='all'?[0,0,2500,2700]:map.getAttribute('viewBox').trim().split(/[\s,]+/).map(Number);
   const capture=()=>snapshot(box,$('map-export-legend').checked);
   const snap=$('map-export-view').value==='all'&&withView?withView(box,capture):capture();
   const canvas=await raster(snap,$('map-export-style').value==='poster');
   const format=$('map-export-format').value;let blob;if(format==='pdf'){const j=await toBlob(canvas,'image/jpeg',.96);blob=pdf(new Uint8Array(await j.arrayBuffer()),canvas.width,canvas.height)}else blob=await toBlob(canvas,format==='jpg'?'image/jpeg':'image/png',.94);
   const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='متروی-نیویورک.'+format;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),60000);status.textContent='خروجی آماده شد.';
  }catch(e){console.error('Map export failed',e);status.textContent='ساخت خروجی ممکن نشد؛ دوباره تلاش کنید.'}finally{button.disabled=false}
 };
};