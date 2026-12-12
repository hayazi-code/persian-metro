/* Line exploration: uniform route emphasis; retain full network context. */
window.MetroLineExplorer=function(ctx){
 const {map,vp,routeMarks,routes,by,select,center,showLines,fa}=ctx;
 const groups=[{ids:'123',classes:'st4 st15',color:'#d82428'},{ids:'456',classes:'st21 st26',color:'#00933c'},{ids:'7',classes:'st10 st27',color:'#b933ad'},{ids:'ACE',classes:'st3 st16',color:'#0039a6'},{ids:'BDFM',classes:'st1 st23 st24',color:'#ff6319'},{ids:'G',classes:'st25',color:'#6cbe45'},{ids:'JZ',classes:'st5 st28',color:'#996633'},{ids:'L',classes:'st7',color:'#888b90'},{ids:'NQRW',classes:'st6 st13 st14',color:'#fccc0a'},{ids:'S',classes:'st20',color:'#808183'},{ids:'SI',classes:'st19 st29',color:'#006bb6'}];
 const groupFor=id=>groups.find(g=>id==='SI'?g.ids==='SI':g.ids!=='SI'&&g.ids.includes(id));
 const exact={'1':['polyline2744'],'7':['polyline2670','polyline2758','polyline2760'],'G':['polyline2756'],'L':['polyline2644'],
 '2':['polyline2678','focus-red-2-trunk','path2738'],
 '3':['polyline2736','polyline2770'],
 '4':['polyline2648','focus-green-4-south-link','polyline2794','polyline2626'],
 '5':['polyline2694','focus-green-45-trunk','polyline2796','polyline2798'],
 '6':['polyline2646'],
 'A':['polyline2726','polyline2730','polyline2776','polyline2680','polyline2686'],
 'C':['polyline2732','polyline2730','focus-blue-c-brooklyn','polyline2792'],
 'J':['polyline2698'],
 'Z':['polyline2742','focus-brown-jz-south'],
 'S':['line2676','line2800','polyline2684'],
 'SI':['polyline2714'],
 'E':['polyline2682','polyline2650','focus-blue-e-manhattan','polyline2640'],
 // Orange services use the standard routes in the station catalog, not the whole color family.
 'F':['polyline26622','focus-orange-local-south','polyline2774','line2638','polyline2764','line2750','polyline2666','polyline26661'],
 'B':['polyline2672','polyline2674','focus-orange-b-brighton'],
 'D':['focus-orange-d-north','focus-orange-bd-south','polyline2722','line2720'],
 'M':['polyline2662','polyline2642'],
 'Q':['path43216','focus-yellow-q-brooklyn'],
 'N':['polyline2630','focus-yellow-bridge','polyline2692','line2690'],
 'R':['polyline2746','focus-yellow-midtown','line2772','focus-yellow-broadway','polyline2634','polyline2632'],
 'W':['polyline2628','line2772','focus-yellow-broadway','focus-yellow-whitehall','path47686']};
 // Focus-only segments reproduce shared portions of existing SVG paths without
 // displaying their unrelated continuations. Coordinates are source-map units.
 // Crop source polylines at service junctions rather than lighting an entire
 // color family. Regular map-era patterns; peak-only branches are not inferred.
 const routeSegments=[
  ['focus-red-2-trunk','polyline2736','st15',d=>d.replace('M379.6,574.3h75.4v181.3','M455,621.2v134.4')],
  ['focus-green-45-trunk','polyline2648','st26',()=> 'M605.1,633.7V1241.6l-20,20v443.1l-8.1,8.1'],
  ['focus-green-4-south-link','polyline2796','st26',()=> 'M583,1706.7L557.7,1732V1832.3'],
  ['focus-blue-c-brooklyn','polyline2776','st3',()=> 'M835.1,1940v9.2h188.6l38.4-38.4'],
  ['focus-brown-jz-south','polyline2698','st5',()=> 'M927.8,1581H638v139l-16,16v110.5']
 ];
 for(const [id,sourceId,cls,crop] of routeSegments){
  const source=map.querySelector('#'+sourceId);if(!source)continue;
  const d=source.getAttribute('d'),part=crop(d);
  if(!part||part===d)continue;
  const p=document.createElementNS('http://www.w3.org/2000/svg','path');
  p.id=id;p.setAttribute('class',cls+' focus-only-segment');p.setAttribute('d',part);
  p.setAttribute('fill','none');p.setAttribute('aria-hidden','true');source.parentNode.insertBefore(p,source.nextSibling);
 }
 const source=map.querySelector('#polyline2636');
 if(source){
  const shared={
   'focus-yellow-bridge':'M568.8,1622.5h173.5L940.7,1820.9',
   'focus-yellow-midtown':'M789.7,1065H380.8',
   // The source polyline joins unrelated Broadway-local and Q Brooklyn artwork.
   // Q's own Manhattan track is path43216, including its Second Avenue branch.
   'focus-yellow-broadway':source.getAttribute('d').split('M568.8')[0],
   'focus-yellow-q-brooklyn':'M568.8'+source.getAttribute('d').split('M568.8')[1],
   'focus-yellow-whitehall':'M535.2,1570.1v10.1c3.9,3.3,6.9,7.4,10.5,11v103.8l-38.5,38.5V1837L527.6,1857.4'
  };
  for(const [id,d] of Object.entries(shared)){const p=document.createElementNS('http://www.w3.org/2000/svg','path');p.id=id;p.setAttribute('class','st6 focus-only-segment');p.setAttribute('d',d);p.setAttribute('fill','none');p.setAttribute('aria-hidden','true');source.parentNode.insertBefore(p,source.nextSibling)}
 }
 // E: Jamaica Center via Queens Boulevard and 53rd Street, then the
 // shared Eighth Avenue local trunk only as far as the WTC spur.
 const eTrunk=map.querySelector('#polyline2732');
 if(eTrunk){
  const p=document.createElementNS('http://www.w3.org/2000/svg','path');
  p.id='focus-blue-e-manhattan';p.setAttribute('class','st3 focus-only-segment');
  p.setAttribute('d','M261.4,1149V1407.6L443.4,1512.6V1644.6');
  p.setAttribute('fill','none');p.setAttribute('aria-hidden','true');
  eTrunk.parentNode.insertBefore(p,eTrunk.nextSibling);
 }
 // Orange trunk is shared in the original SVG. Split only the highlighting
 // overlay, leaving original artwork and default full-network map untouched.
 const orange=map.querySelector('#polyline2664');
 if(orange){
  const segments={
   'focus-orange-local-south':'M463.3,1127.7V1537.7H669.8',
   'focus-orange-b-brighton':'M1490.4,2473.5l23.6-23.6v-19.3l-218.4-218.4-30.6-53-526.6-526.6h-46.4v-84.9h-238.7v-420H271.4',
   'focus-orange-d-north':'M453.3,1127.7h-212l.4-424-10-10-.4-125.1,41.7-41.6,70.8-70.8h257.2V118h41',
   'focus-orange-bd-south':'M453.3,1127.7V1547.7H692v84.9h46.4L916.8,1811'
  };
  for(const [id,d] of Object.entries(segments)){
   const p=document.createElementNS('http://www.w3.org/2000/svg','path');
   p.id=id;p.setAttribute('class','st24 focus-only-segment');p.setAttribute('d',d);
   p.setAttribute('fill','none');p.setAttribute('aria-hidden','true');orange.parentNode.insertBefore(p,orange.nextSibling);
  }
 }
 // Normal local service order, matching the December 2025 map concept, not live schedules.
 const names={
 '1':'پارک ون کورتلند ـ خیابان ۲۴۲|خیابان ۲۳۸|خیابان ۲۳۱|خیابان ۲۲۵ ـ ماربل هیل|خیابان ۲۱۵|خیابان ۲۰۷|خیابان دایکمن|خیابان ۱۹۱|خیابان ۱۸۱|خیابان ۱۶۸|خیابان ۱۵۷|خیابان ۱۴۵|خیابان ۱۳۷ ـ دانشگاه سیتی|خیابان ۱۲۵|خیابان ۱۱۶ ـ دانشگاه کلمبیا|خیابان ۱۱۰ ـ کلیسای جامع|خیابان ۱۰۳|خیابان ۹۶|خیابان ۸۶|خیابان ۷۹|خیابان ۷۲|خیابان ۶۶ ـ مرکز لینکلن|خیابان ۵۹ ـ میدان کلمبوس|خیابان ۵۰|میدان تایمز ـ خیابان ۴۲|خیابان ۳۴ ـ ایستگاه پن|خیابان ۲۸|خیابان ۲۳|خیابان ۱۸|خیابان ۱۴|خیابان کریستوفر|خیابان هیوستون|خیابان کانال|خیابان فرانکلین|خیابان چمبرز|مرکز تجارت جهانی ـ خیابان کورتلند|خیابان رکتور|ساوت فری',
 '7':'خیابان ۳۴ ـ هادسن یاردز|میدان تایمز ـ خیابان ۴۲|خیابان پنجم|گرند سنترال ـ خیابان ۴۲|بلوار ورنون ـ خیابان جکسون|خیابان هانترز پوینت|میدان کورت|کویینزبورو پلازا|خیابان ۳۳ ـ راوسون|خیابان ۴۰ ـ لوری|خیابان ۴۶ ـ بلیس|خیابان ۵۲|خیابان ۶۱ ـ وودساید|خیابان ۶۹|خیابان ۷۴ ـ برادوی|خیابان ۸۲ ـ جکسون هایتس|خیابان ۹۰ ـ اِلمهرست|بلوار جانکشن|خیابان ۱۰۳ ـ کرونا پلازا|خیابان ۱۱۱|متس ـ ویلتس پوینت|فلاشینگ ـ خیابان اصلی',
 'G':'میدان کورت|خیابان ۲۱|خیابان گرین‌پوینت|خیابان ناسائو|خیابان متروپولیتن|برادوی|خیابان فلاشینگ|خیابان‌های میرتل و ویلوبی|خیابان‌های بدفورد و نوسترند|خیابان کلاسن|خیابان‌های کلینتون و واشینگتن|خیابان فالتن|خیابان‌های هویت و شرمرهورن|خیابان برگن|خیابان کرول|خیابان‌های اسمیت و ۹|خیابان چهارم ـ خیابان ۹|خیابان هفتم|خیابان ۱۵ ـ پارک پراسپکت|پارک‌وی فورت همیلتن|خیابان چرچ',
 'L':'خیابان هشتم|خیابان ششم|خیابان ۱۴ ـ میدان یونیون|خیابان سوم|خیابان اول|خیابان بدفورد|خیابان لوریمر|خیابان گراهام|خیابان گرند|خیابان مونتروز|خیابان مورگان|خیابان جفرسون|خیابان دکلب|خیابان‌های میرتل و وایکاف|خیابان هالزی|خیابان ویلسون|خیابان بوشویک ـ خیابان ابردین|تقاطع برادوی|خیابان آتلانتیک|خیابان ساتر|خیابان لیوونیا|خیابان نیو لاتس|خیابان ۱۰۵ شرقی|کنارسی ـ پارک‌وی راکاوی'
 };
 const panel=document.getElementById('lines'),grid=panel.querySelector('.route-grid');
 const keys=Object.keys(routeMarks);
 const pathClasses=[...new Set(groups.flatMap(g=>g.classes.split(' ')))];
 const tracks=[...map.querySelectorAll(pathClasses.map(c=>'path.'+c+',polyline.'+c+',line.'+c).join(','))].filter(n=>!n.closest('.metro-legend-part')&&!/^line(?:58|59|60|61|62|64)\d/.test(n.id));
 const details=document.createElement('section');details.id='line-explorer-details';details.hidden=true;grid.after(details);
 const chip=document.createElement('div');chip.id='line-explorer-chip';chip.hidden=true;chip.setAttribute('aria-label','نمای خط');vp.append(chip);
 let active=null,reverse=false,selectedEntry=null;
 // The source contains transfer connectors, PATH/rail, station dots and route glyphs
 // as independent vector primitives. Dim transit context, never geographic surfaces.
 let filtered=[];
 function unfilter(){for(const n of filtered)n.classList.remove('line-context-dimmed','line-transfer-relevant','line-transfer-muted');filtered=[]}
 function dim(n){if(n.closest('.metro-legend-part'))return;if(!n.classList.contains('line-context-dimmed')){n.classList.add('line-context-dimmed');filtered.push(n)}}
 function emphasizeContext(id,lit){
  unfilter();
  const inv=map.getCTM()?.inverse();if(!inv)return;
  const samples=[];
  for(const n of lit){try{const t=inv.multiply(n.getCTM()),len=n.getTotalLength(),steps=Math.max(1,Math.ceil(len/5));for(let i=0;i<=steps;i++){const p=n.getPointAtLength(len*i/steps);samples.push([t.a*p.x+t.c*p.y+t.e,t.b*p.x+t.d*p.y+t.f])}}catch(_){}}
  if(!samples.length)return;
  const cells=new Map(),size=32;
  for(const p of samples){const k=Math.floor(p[0]/size)+','+Math.floor(p[1]/size);if(!cells.has(k))cells.set(k,[]);cells.get(k).push(p)}
  function near(x,y,r){for(let a=Math.floor((x-r)/size);a<=Math.floor((x+r)/size);a++)for(let b=Math.floor((y-r)/size);b<=Math.floor((y+r)/size);b++)for(const p of cells.get(a+','+b)||[])if((p[0]-x)**2+(p[1]-y)**2<=r*r)return true;return false}
  function box(n){try{const b=n.getBBox(),t=inv.multiply(n.getCTM());const pts=[[b.x,b.y],[b.x+b.width,b.y],[b.x,b.y+b.height],[b.x+b.width,b.y+b.height]].map(([x,y])=>[t.a*x+t.c*y+t.e,t.b*x+t.d*y+t.f]);return {x:(Math.min(...pts.map(p=>p[0]))+Math.max(...pts.map(p=>p[0])))/2,y:(Math.min(...pts.map(p=>p[1]))+Math.max(...pts.map(p=>p[1])))/2,w:b.width,h:b.height}}catch(_){return null}}
  const stationPoints=[];
  // Source SVG transfer connectors are usually paths (not SVG lines).
  // Classify their actual stroke styles, plus small filled connector bars.
  const transferSelector='path.st2,line.st2,polyline.st2,path.st9,line.st9,polyline.st9,path.st22,line.st22,polyline.st22,path.st18,line.st18,polyline.st18,path[id^="rect"].st61,rect.st61';
  const connectors=[...map.querySelectorAll(transferSelector)].filter(n=>!n.closest('defs,.metro-legend-part')&&!tracks.includes(n));
  for(const n of map.querySelectorAll('[id^="circle"],path.st56,path.st46,path.st71,path.st51')){
   if(n.closest('defs,.metro-legend-part')||tracks.includes(n))continue;
   const b=box(n);if(!b||b.w<2||b.h<2||b.w>19||b.h>19||Math.max(b.w,b.h)/Math.min(b.w,b.h)>1.5)continue;
   if(near(b.x,b.y,6)){stationPoints.push(b);continue}
   dim(n);
  }
  function nearStation(x,y){return stationPoints.some(p=>Math.hypot(p.x-x,p.y-y)<=15)}
  for(const n of connectors){
   const b=box(n);if(!b)continue;
   const filled=n.classList.contains('st61');if(filled&&(Math.min(b.w,b.h)>13||Math.max(b.w,b.h)>65))continue;
   let relevant=false;
   // Only highlight transfer connectors that actually touch a station on the selected tracks.
   try{const t=inv.multiply(n.getCTM()),len=n.getTotalLength();for(const d of [0,len]){const p=n.getPointAtLength(d),x=t.a*p.x+t.c*p.y+t.e,y=t.b*p.x+t.d*p.y+t.f;if(nearStation(x,y))relevant=true}}catch(e){relevant=nearStation(b.x,b.y)}
   if(n.classList.contains('st18'))relevant=false;
   n.classList.add(relevant?'line-transfer-relevant':'line-transfer-muted');filtered.push(n);
  }
  const norm=s=>(s||'').normalize('NFKC').replace(/[يى]/g,'ی').replace(/ك/g,'ک').replace(/[۰-۹]/g,c=>String('۰۱۲۳۴۵۶۷۸۹'.indexOf(c))).replace(/[٠-٩]/g,c=>String('٠١٢٣٤٥٦٧٨٩'.indexOf(c))).replace(/خیابان‌های|خیابانهای|خیابان|بلوار|ایستگاه|پارک‌وی|پارکوی|جاده|میدان/g,'').replace(/[\s‌‍ـ،\-–—ٔ\u064b-\u0652]/g,'');
  const expected=(names[id]||'').split('|').filter(Boolean).map(norm);
  const known=new Set([...(routes[id]||[]),...(ctx.catalog?.list(id)||[]).map(e=>e.id)]);
  for(const n of map.querySelectorAll('g[data-kind="station"],g[data-kind="major"]')){
   const b=box(n),name=norm(n.getAttribute('aria-label')),match=expected.some(v=>v===name||(v.length>=5&&name.length>=5&&(v.includes(name)||name.includes(v))));
   const stop=n.getAttribute('data-stop');
   const verified=ctx.catalog?.idsFor(n)||[];if(verified.length){if(!verified.some(x=>known.has(x)))dim(n);continue}
   const close=b&&near(b.x,b.y,expected.length?(match?100:18):45);
   if(!(known.has(stop)||(close&&(!expected.length||match||stationPoints.some(p=>Math.hypot(p.x-b.x,p.y-b.y)<14)))))dim(n);
  }
  for(const n of map.querySelectorAll('.hit[data-stop]')){const s=by[n.dataset.stop];if(!s||!(known.has(s.id)||near(s.x,s.y,6)))dim(n)}
  const target=label(id);
  for(const n of map.querySelectorAll('g[id^="fa-path"][aria-label^="خط "],g[data-kind="route"]')){
   if(n.getAttribute('aria-label')!==target)dim(n);else if(isExact(id)){const b=box(n);if(b&&!near(b.x,b.y,8))dim(n)}
  }
  // Additional accessibility pictograms and non-subway transportation markers.
  for(const n of map.querySelectorAll('g[data-kind="rail"],g[data-kind="airport"],[aria-label*="دسترس‌پذیر"],[aria-label*="ویلچر"]'))dim(n);
  ctx.relayout?.();
 }

 const label=id=>routeMarks[id]?.match(/aria-label="([^"]+)"/)?.[1]||'خط';
 const badge=id=>routeMarks[id]||'';
 // Route lettering and its colored disc are separate pieces of SVG artwork.
 // Cover the original disc footprint so taps on empty space inside the letter
 // select that explicit service rather than an underlying track.
 for(const glyph of map.querySelectorAll('g[id^="fa-path"][aria-label^="خط "]')){
  if(glyph.closest('defs,.metro-legend-part')||!keys.some(id=>label(id)===glyph.getAttribute('aria-label')))continue;
  if(!/scale\(0\.205\)\s*translate\(-26 -26\)/.test(glyph.getAttribute('transform')||''))continue;
  const hit=document.createElementNS('http://www.w3.org/2000/svg','circle');
  hit.setAttribute('class','route-roundel-hit');hit.setAttribute('cx','26');hit.setAttribute('cy','26');hit.setAttribute('r','25');hit.setAttribute('fill','transparent');hit.setAttribute('pointer-events','all');hit.setAttribute('aria-hidden','true');hit.style.cursor='pointer';glyph.insertBefore(hit,glyph.firstChild);
 }
 function isExact(id){return !!exact[id]&&exact[id].every(x=>map.querySelector('#'+x))}
 function clear(){dismissPicker();unfilter();active=null;reverse=false;map.classList.remove('line-focus');for(const n of tracks)n.classList.remove('line-background-dimmed','line-lit');for(const b of grid.querySelectorAll('button[data-line]'))b.setAttribute('aria-pressed','false');grid.hidden=false;details.hidden=true;chip.hidden=true;details.replaceChildren();chip.replaceChildren();ctx.relayout?.()}
 function makeButton(text,fn){const b=document.createElement('button');b.type='button';b.textContent=text;b.onclick=fn;return b}
 function render(){if(!active)return;const id=active,g=groupFor(id),precise=isExact(id);details.hidden=false;details.replaceChildren();details.style.setProperty('--route-color',g.color);
 const title=document.createElement('div');title.className='line-explorer-title';title.innerHTML=badge(id);const strong=document.createElement('strong');strong.textContent=label(id);title.append(strong,makeButton('همهٔ خطوط',clear));details.append(title);
 const note=document.createElement('p');note.className='muted line-route-note';note.textContent=precise?'فهرست بر پایهٔ مسیر معمول؛ تغییرات موقت سرویس ممکن است متفاوت باشد.':'مسیر اختصاصی این خط در دسترس نیست؛ فقط فهرست ایستگاه‌ها نمایش داده می‌شود.';details.append(note);const info=document.createElement('details');info.className='line-route-info';const summary=document.createElement('summary');summary.textContent=precise?'دربارهٔ مسیر':'مسیر در دسترس نیست';const explanation=document.createElement('p');explanation.textContent=note.textContent;info.append(summary,explanation);details.append(info);
 let entries=ctx.catalog?.list(id)||[];if(!entries.length)entries=names[id]?names[id].split('|').map(name=>({name})):Array.isArray(routes[id])?routes[id].filter(s=>by[s]).map(s=>({name:by[s].name,id:s,ids:[s]})):[];
 if(!entries.length){const p=document.createElement('p');p.className='muted';p.textContent='ترتیب ایستگاه‌های این خط هنوز ثبت نشده است.';details.append(p);return}
 const head=document.createElement('div');head.className='line-explorer-order';const h=document.createElement('h3');h.textContent='ایستگاه‌ها · '+fa(entries.length);head.append(h,makeButton('وارونه‌کردن ترتیب',()=>{reverse=!reverse;render()}));details.append(head);
 if(reverse)entries=entries.slice().reverse();const list=document.createElement('ol');list.className='line-explorer-stops';
 for(const entry of entries){const li=document.createElement('li');if(entry.id){const b=makeButton(entry.name,()=>{selectedEntry=entry.id;for(const other of list.querySelectorAll('button[data-station-id]'))other.setAttribute('aria-current',String(other.dataset.stationId===selectedEntry));ctx.openEntry(entry,id)});b.dataset.stationId=entry.id;b.setAttribute('aria-current',String(selectedEntry===entry.id));li.append(b)}else li.textContent=entry.name;list.append(li)}details.append(list);
 }
 function activate(id,fromMenu=false){dismissPicker();if(!groupFor(id))return;if(active===id){clear();return}clear();active=id;reverse=false;grid.hidden=true;const precise=isExact(id),set=new Set(exact[id]||[]);map.classList.add('line-focus');for(const n of tracks){const synthetic=n.classList.contains('focus-only-segment');const on=precise&&set.has(n.id);n.classList.toggle('line-background-dimmed',!on&&!synthetic);n.classList.toggle('line-lit',on)}emphasizeContext(id,tracks.filter(n=>n.classList.contains('line-lit')));for(const b of grid.querySelectorAll('button[data-line]'))b.setAttribute('aria-pressed',String(b.dataset.line===id));chip.hidden=false;chip.replaceChildren();const routeSeg=document.createElement('span');routeSeg.className='line-chip-route';routeSeg.innerHTML=badge(id);const msg=document.createElement('span');msg.textContent=label(id);if(!precise){routeSeg.title='مسیر اختصاصی این خط در دسترس نیست.';routeSeg.setAttribute('aria-label',label(id)+' · مسیر در دسترس نیست')}routeSeg.append(msg);const stationsBtn=makeButton('ایستگاه‌ها',showLines);stationsBtn.className='chip-stations';const dismiss=makeButton('×',clear);dismiss.className='chip-close';dismiss.setAttribute('aria-label','بازگشت به همهٔ خطوط');chip.append(routeSeg,stationsBtn,dismiss);render();if(!fromMenu&&matchMedia('(max-width:700px)').matches)ctx.hideSidebar()}
 // Group the route roundels by their existing color family; each remains an independent control.
 const familyRows=document.createDocumentFragment();
 for(const group of groups){
  const ids=keys.filter(id=>groupFor(id)===group);
  if(!ids.length)continue;
  const row=document.createElement('div');row.className='route-family';
  for(const id of ids){
   const button=document.createElement('button');button.type='button';button.className='route-key';button.innerHTML=badge(id);button.dataset.line=id;
   button.setAttribute('aria-label',label(id));button.setAttribute('aria-pressed','false');button.title='نمای '+label(id);
   const mark=button.querySelector('svg');if(mark){mark.setAttribute('aria-hidden','true');mark.setAttribute('focusable','false')}
   button.onclick=()=>activate(id,true);row.append(button);
  }
  familyRows.append(row);
 }
 grid.replaceChildren(familyRows);grid.classList.add('route-grid-grouped');
 // Direct map tapping uses a screen-space hit radius without adding visible
 // strokes or overlays. Index source geometry once in stable map coordinates.
 const trackSet=new Set(tracks);
 for(const n of tracks)n.classList.add('line-tappable');
 const picker=document.createElement('div');picker.id='line-tap-picker';picker.hidden=true;picker.setAttribute('role','group');picker.setAttribute('aria-label','انتخاب خط');vp.append(picker);
 let hitIndex=null;
 function dismissPicker(){picker.hidden=true;picker.replaceChildren()}
 function buildHitIndex(){
  const root=map.getCTM();if(!root)return [];
  const inverse=root.inverse(),result=[];
  for(const n of tracks){try{
   const group=groups.find(g=>g.classes.split(' ').some(k=>n.classList.contains(k)));if(!group)continue;
   const t=inverse.multiply(n.getCTM()),len=n.getTotalLength();if(!Number.isFinite(len)||len<=0)continue;
   const count=Math.max(1,Math.ceil(len/4)),points=[];
   for(let i=0;i<=count;i++){const p=n.getPointAtLength(len*i/count);points.push([t.a*p.x+t.c*p.y+t.e,t.b*p.x+t.d*p.y+t.f])}
   result.push({node:n,group,points});
  }catch(_){}}
  return result;
 }
 function distanceTo(entry,x,y){
  let best=Infinity;const pts=entry.points;
  for(let i=1;i<pts.length;i++){
   const [a,b]=pts[i-1],[c,d]=pts[i],dx=c-a,dy=d-b,den=dx*dx+dy*dy;
   if(den>100)continue; // Skip jumps between disconnected SVG subpaths.
   const t=den?Math.max(0,Math.min(1,((x-a)*dx+(y-b)*dy)/den)):0;
   best=Math.min(best,(x-a-t*dx)**2+(y-b-t*dy)**2);
  }return Math.sqrt(best);
 }
 function visibleTrack(n){
  return !n.classList.contains('focus-only-segment')||n.classList.contains('line-lit');
 }
 function chooseAt(ids,event,uncertain){
  dismissPicker();
  const head=document.createElement('div');head.className='line-tap-head';
  const heading=document.createElement('strong');heading.textContent=uncertain?'خطوط هم‌رنگ':'کدام خط؟';
  const close=makeButton('×',dismissPicker);close.setAttribute('aria-label','بستن انتخاب خط');head.append(heading,close);picker.append(head);
  if(uncertain){const note=document.createElement('p');note.textContent='مسیر اختصاصی بعضی از این خطوط هنوز مشخص نشده است.';picker.append(note)}
  const row=document.createElement('div');row.className='line-tap-options';
  for(const id of ids){
   const b=makeButton('',null);b.dataset.line=id;b.innerHTML=badge(id);
   b.setAttribute('aria-label',label(id));b.title=label(id);
   const mark=b.querySelector('svg');if(mark){mark.setAttribute('aria-hidden','true');mark.setAttribute('focusable','false')}
   // A chooser selection is explicit: never reinterpret it as a map tap or toggle it off.
   b.addEventListener('click',e=>{e.preventDefault();e.stopPropagation();const route=e.currentTarget.dataset.line;if(!ids.includes(route))return;dismissPicker();if(active!==route)activate(route)});
   row.append(b)
  }
  picker.append(row);picker.hidden=false;
  const rect=vp.getBoundingClientRect(),w=picker.offsetWidth,h=picker.offsetHeight;
  picker.style.left=Math.max(8,Math.min(rect.width-w-8,event.clientX-rect.left-w/2))+'px';
  let y=event.clientY-rect.top-h-14;if(y<8)y=event.clientY-rect.top+14;
  picker.style.top=Math.max(8,Math.min(rect.height-h-8,y))+'px';
  if(event.pointerType!=='touch'&&!matchMedia('(pointer:coarse)').matches)picker.querySelector('.line-tap-options button')?.focus({preventScroll:true});
 }
 function handleTap(e){
  dismissPicker();
  if(e.detail===0||e.target.closest('[data-stop],g[data-kind="station"],g[data-kind="major"]'))return false;
  const glyph=e.target.closest('g[id^="fa-path"][aria-label^="خط "],g[data-kind="route"][aria-label^="خط "]');
  if(glyph){const id=keys.find(k=>label(k)===glyph.getAttribute('aria-label'));if(id&&groupFor(id)){if(active!==id)activate(id);return true}}
  if(e.target.closest('[id^="circle"]'))return false;
  const screen=map.getScreenCTM();if(!screen)return false;
  const inv=screen.inverse(),x=inv.a*e.clientX+inv.c*e.clientY+inv.e,y=inv.b*e.clientX+inv.d*e.clientY+inv.f;
  const scale=Math.hypot(screen.a,screen.b);if(!(scale>0))return false;
  if(!hitIndex)hitIndex=buildHitIndex();
  const tolerance=Math.min(35,Math.max(5,12/scale));
  const direct=e.target.closest('path,polyline,line');
  const measured=hitIndex.map(v=>({...v,distance:distanceTo(v,x,y)}));
  const hits=measured.filter(v=>visibleTrack(v.node)&&v.distance<=tolerance).sort((a,b)=>a.distance-b.distance);
  const chosen=hits.find(v=>v.node===direct&&trackSet.has(direct))||hits[0];if(!chosen)return false;
  if(active&&chosen.node.classList.contains('line-lit')&&isExact(active)){clear();return true}
  const family=keys.filter(k=>groupFor(k)===chosen.group);
  const matched=family.filter(k=>isExact(k)&&measured.some(v=>v.group===chosen.group&&exact[k].includes(v.node.id)&&v.distance<=Math.max(2.5,chosen.distance+1.5)));
  const unknown=family.filter(k=>!isExact(k));
  // For completely mapped families select from only the matching services.
  // For incomplete families never assert unverified segment membership.
  const uncertain=unknown.length>0||matched.length===0;
  const candidates=uncertain?family:matched;
  if(candidates.length===1){activate(candidates[0]);return true}
  if(candidates.length>1){chooseAt(candidates,e,uncertain);return true}
  return false;
 }
 map.addEventListener('pointerdown',dismissPicker);
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!picker.hidden){dismissPicker();e.preventDefault()}});
 document.addEventListener('pointerdown',e=>{if(!picker.hidden&&!picker.contains(e.target)&&!map.contains(e.target))dismissPicker()});
 function distanceToRoute(id,x,y){
  if(!hitIndex)hitIndex=buildHitIndex();
  const precise=isExact(id),ids=exact[id]||[];
  let d=Infinity;for(const v of hitIndex)if(precise&&ids.includes(v.node.id))d=Math.min(d,distanceTo(v,x,y));
  return d;
 }
 function markEntry(id,route){
  if(active!==route)return;
  selectedEntry=id;
  for(const b of details.querySelectorAll('button[data-station-id]'))b.setAttribute('aria-current',String(b.dataset.stationId===id));
 }
 return {handleTap,distanceToRoute,activeRoute:()=>active,markEntry,focusRoute:id=>{if(active!==id)activate(id)}};

};
