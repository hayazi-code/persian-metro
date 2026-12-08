// Run: node --test tests/mobile-pan-capture.test.cjs
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const source=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
const start=source.indexOf('const pointers=new Map();');
const end=source.indexOf('// Safari trackpad magnification',start);
assert.ok(start>=0&&end>start,'gesture source must exist');
function setup(){
 const events=new Map(),winEvents=new Map(),captured=new Set(),frames=new Map(),classes=new Set();let nextFrame=0,updates=0,layouts=0;
 const map={addEventListener:(n,f)=>events.set(n,f),setPointerCapture:id=>captured.add(id),hasPointerCapture:id=>captured.has(id),classList:{add:n=>classes.add(n),remove:n=>classes.delete(n),contains:n=>classes.has(n)},getBoundingClientRect:()=>({width:300,height:400,left:0,top:0})};
 const ctx=vm.createContext({map,window:{addEventListener:(n,f)=>winEvents.set(n,f)},view:[0,0,300,400],baseW:1000,drag:null,suppress:false,activeRegion:null,$:()=>({textContent:'نمای سفارشی'}),setActiveRegion(){},setView:v=>{ctx.view=v;updates++},scheduleLabelLayout:()=>{layouts++},requestAnimationFrame:f=>{frames.set(++nextFrame,f);return nextFrame},cancelAnimationFrame:id=>frames.delete(id),point:(x,y)=>[x/300,y/400]});
 vm.runInContext(source.slice(start,end),ctx);
 const child={};
 const tick=()=>{const pending=[...frames.values()];frames.clear();pending.forEach(f=>f())};
 const fire=(type,id,x,y,target=map,flush=true)=>{events.get(type)({type,pointerId:id,pointerType:'touch',clientX:x,clientY:y,target});if(flush)tick()};
 return {ctx,map,child,fire,captured,tick,stats:()=>({updates,layouts,queued:frames.size})};
}
test('implicit SVG child capture loss does not cancel an active pan',()=>{
 const {ctx,child,fire}=setup();
 fire('pointerdown',1,100,100,child);
 fire('pointermove',1,110,100,child);
 assert.equal(ctx.view[0],-10);
 fire('lostpointercapture',1,110,100,child);
 fire('pointermove',1,140,100);
 assert.equal(ctx.view[0],-40);
 fire('pointerup',1,140,100);
 fire('pointermove',1,160,100);
 assert.equal(ctx.view[0],-40);
 assert.equal(ctx.suppress,true);
});
test('pinch capture handoff and transition to one-finger pan',()=>{
 const {ctx,child,fire}=setup();
 fire('pointerdown',1,100,100,child);
 fire('pointerdown',2,200,100,child);
 fire('lostpointercapture',1,100,100,child);
 fire('lostpointercapture',2,200,100,child);
 fire('pointermove',2,250,100);
 assert.equal(ctx.view[2],200);
 fire('pointerup',2,250,100);
 const x=ctx.view[0];
 fire('pointermove',1,120,100);
 assert.ok(ctx.view[0]<x);
});
test('real map capture loss cancels pan; ordinary tap is not suppressed',()=>{
 const {ctx,fire,captured}=setup();
 fire('pointerdown',1,100,100);
 fire('pointerup',1,100,100);
 assert.equal(ctx.suppress,false);
 fire('pointerdown',2,100,100);
 fire('pointermove',2,120,100);
 const x=ctx.view[0];
 captured.delete(2);
 fire('lostpointercapture',2,120,100);
 fire('pointermove',2,150,100);
 assert.equal(ctx.view[0],x);
 assert.equal(ctx.suppress,true);
});

test('rapid touch events coalesce and the final coordinate is flushed on release',()=>{
 const {ctx,fire,child,tick,stats}=setup();
 fire('pointerdown',1,100,100,child);
 fire('pointermove',1,110,100,child,false);
 fire('pointermove',1,125,100,child,false);
 assert.deepEqual(stats(),{updates:0,layouts:0,queued:1});
 tick();assert.equal(ctx.view[0],-25);assert.equal(stats().updates,1);
 fire('pointermove',1,140,100,child,false);
 fire('pointerup',1,140,100,child,false);
 assert.equal(ctx.view[0],-40);assert.deepEqual(stats(),{updates:2,layouts:1,queued:0});
});
test('queued pan is flushed before the second finger anchors a pinch',()=>{
 const {ctx,fire,child,stats}=setup();
 fire('pointerdown',1,100,100,child);
 fire('pointermove',1,130,100,child,false);
 fire('pointerdown',2,230,100,child,false);
 assert.equal(ctx.view[0],-30);assert.equal(stats().queued,0);
 fire('pointermove',2,280,100);
 assert.equal(ctx.view[2],200);
 fire('pointerup',2,280,100);const x=ctx.view[0];
 fire('pointermove',1,150,100);assert.ok(ctx.view[0]<x);
 fire('pointerup',1,150,100);assert.equal(stats().layouts,1);
});
test('minor finger wobble remains a tap, cancellation clears queued motion',()=>{
 const {ctx,fire,stats}=setup();
 fire('pointerdown',1,100,100);fire('pointermove',1,103,101);fire('pointerup',1,103,101);
 assert.equal(ctx.suppress,false);assert.equal(stats().updates,0);
 fire('pointerdown',2,100,100);fire('pointermove',2,130,100,undefined,false);fire('pointercancel',2,130,100);
 assert.equal(ctx.suppress,true);assert.equal(stats().queued,0);
});

test('adaptive labels skip a queued pass during drag and resume afterward',()=>{
 const first=source.indexOf('function scheduleLabelLayout(){'),last=source.indexOf('function layoutMapLabels(){',first);
 assert.ok(first>=0&&last>first);
 let dragging=false,layouts=0;const frames=[];
 const ctx=vm.createContext({map:{classList:{contains:()=>dragging}},requestAnimationFrame:f=>(frames.push(f),frames.length),layoutMapLabels:()=>layouts++});
 vm.runInContext('let labelFrame=0,labelDisabled=false,labelScene=null;'+source.slice(first,last),ctx);
 ctx.scheduleLabelLayout();dragging=true;frames.shift()();ctx.scheduleLabelLayout();
 assert.equal(layouts,0);assert.equal(frames.length,0);
 dragging=false;ctx.scheduleLabelLayout();frames.shift()();assert.equal(layouts,1);
});
