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
 const events=new Map(),winEvents=new Map(),captured=new Set();
 const map={addEventListener:(n,f)=>events.set(n,f),setPointerCapture:id=>captured.add(id),hasPointerCapture:id=>captured.has(id),classList:{add(){},remove(){}},getBoundingClientRect:()=>({width:300,height:400,left:0,top:0})};
 const ctx=vm.createContext({map,window:{addEventListener:(n,f)=>winEvents.set(n,f)},view:[0,0,300,400],baseW:1000,drag:null,suppress:false,activeRegion:null,$:()=>({textContent:'نمای سفارشی'}),setActiveRegion(){},setView:v=>{ctx.view=v},point:(x,y)=>[x/300,y/400]});
 vm.runInContext(source.slice(start,end),ctx);
 const child={};
 const fire=(type,id,x,y,target=map)=>events.get(type)({type,pointerId:id,pointerType:'touch',clientX:x,clientY:y,target});
 return {ctx,map,child,fire,captured};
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
