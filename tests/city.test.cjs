const fs=require('fs'),vm=require('vm'),assert=require('assert');
let s=fs.readFileSync('city.html','utf8').split('<script>')[1].split('</script>')[0];new Function(s);
const mock={dataset:{},style:{},add(){},getContext(){return {setTransform(){}}},addEventListener(){}};
vm.runInNewContext(s.split('labels();refresh();')[0]+`
assert.equal(ids.length,496);assert.equal(patterns.length,261);assert(!network.skipped.length);
for(let id of ids)assert(names[id]&&routes[id]);
for(let p of patterns)for(let j=1;j<p.stops.length;j++){
 let leg=tracks[p.legs[j-1]];assert(leg.len>1);assert(distance(leg.p[0],points[p.stops[j-1].slice(0,-1)])<105);assert(distance(leg.p.at(-1),points[p.stops[j].slice(0,-1)])<105);
}
assert(!findLeg('3','x',['239S','101N'],0));
assert(findLeg('3','x',['239S','248S','249S'],0));
const t=10000,stop={trip:'test',route:'3',id:'239S',a:t+35,d:t+40,source:t,destination:'257'};
const rows=[{...stop,vehicle:true,state:2,stampV:t},stop,{...stop,id:'248S',a:t+110,d:t+116},{...stop,id:'249S',a:t+175,d:t+180}];
let firstTrain=build(rows,t)[0];assert(firstTrain);
let fleet=reconcile([], [firstTrain],rows,t);
let held=reconcile(fleet,[],[],t+3);
assert.equal(held.length,1);assert(held[0].held);assert.deepEqual(pos(held[0],t+4),pos(held[0],t+65));
assert(opacity(held[0],t+68)<opacity(held[0],t+20));
assert.equal(reconcile(held,[],[],t+78).length,0);
let recovery=reconcile(held,build(rows,t+30),rows,t+30);
assert.equal(recovery.length,1);assert(!recovery[0].held);
assert.deepEqual(pos(recovery[0],t+30),pos(held[0],t+30));
let station=reconcile(fleet,[],[{...rows[0],state:1,source:t+36,stampV:t+36}],t+36);
assert(station[0].stopped);assert(!station[0].held);
let departure=reconcile(station,build(rows,t+44),rows,t+44);
assert.equal(departure[0].id,'248');assert(distance(pos(station[0],t+44),pos(departure[0],t+44))<2);
let cancelled=reconcile(fleet,[],[{...stop,cancelled:true}],t+5);
assert(cancelled[0].ending);assert(!reconcile(cancelled,[],[],t+11).length);
assert(!reconcile(fleet,[],[],t+181).length);
assert(!reconcile([{...firstTrain,dest:'239',stopped:true,held:true,heldSince:t}],[],[],t+20).length);
let delayed=reconcile(fleet,[{...firstTrain,end:t+70}],rows,t+25)[0];
assert(travelled(delayed,t+25)>=travelled(firstTrain,t+25));
console.log('PASS: missing updates, expiry, recovery, station hold, connected departure, cancellation, stale cutoff, terminal, timing correction');
const clock=now(),online=rows.map(r=>({...r,stampV:clock,source:clock,a:r.a-t+clock,d:r.d-t+clock}));
snapshot={groups:[{stamp:clock-181,rows:[]},{stamp:clock,rows:online}]};
tick();assert.equal(feed.count,1);assert.equal(trains.length,1);
follow=trains[0].key;let wanted=follow;
snapshot=null;tick();assert.equal(follow,wanted);assert(trains[0].held);
snapshot={groups:[{stamp:clock,rows:online}]};tick();assert.equal(follow,wanted);assert(!trains[0].held);
console.log('PASS: partial stale feed, complete interruption, follow selection retained after recovery');
for(let buf of feeds){let f=decodeLive(buf),ts=build(f.rows,f.stamp);console.log(f.stamp,ts.length,new Set(ts.map(o=>o.r)));for(let o of ts)assert(pos(o,f.stamp).every(Number.isFinite))}
`,{feeds:process.argv.slice(2).map(p=>fs.readFileSync(p)),location:{hostname:'localhost'},document:{getElementById:()=>mock},Option:class{},innerWidth:390,innerHeight:844,devicePixelRatio:3,addEventListener(){},assert,console,TextDecoder,Uint8Array})
