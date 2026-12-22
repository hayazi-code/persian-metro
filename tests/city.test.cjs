const fs=require('fs'),vm=require('vm'),assert=require('assert');
let s=fs.readFileSync('city.html','utf8').split('<script>')[1].split('</script>')[0];new Function(s);
const mock={style:{},add(){},getContext(){return {setTransform(){}}},addEventListener(){}};
vm.runInNewContext(s.split('labels();refresh();')[0]+`
assert.equal(ids.length,496);assert.equal(patterns.length,261);assert(!network.skipped.length);
for(let id of ids)assert(names[id]&&routes[id]);
for(let p of patterns)for(let j=1;j<p.stops.length;j++){
 let leg=tracks[p.legs[j-1]];assert(leg.len>1);assert(distance(leg.p[0],points[p.stops[j-1].slice(0,-1)])<105);assert(distance(leg.p.at(-1),points[p.stops[j].slice(0,-1)])<105);
}
assert(!findLeg('3','x',['239S','101N'],0));
assert(findLeg('3','x',['239S','248S','249S'],0));
for(let buf of feeds){let f=decodeLive(buf),ts=build(f.rows,f.stamp);console.log(f.stamp,ts.length,new Set(ts.map(o=>o.r)));for(let o of ts)assert(pos(o,f.stamp).every(Number.isFinite))}
`,{feeds:process.argv.slice(2).map(p=>fs.readFileSync(p)),location:{hostname:'localhost'},document:{getElementById:()=>mock},Option:class{},innerWidth:390,innerHeight:844,devicePixelRatio:3,addEventListener(){},assert,console,TextDecoder,Uint8Array})
