const assert=require('assert'),vm=require('vm'),src=require('fs').readFileSync('city.html','utf8').split('<script>')[1].split('</script>')[0];
const mock={style:{},add(){},getContext(){return {setTransform(){}}}};
vm.runInNewContext(src.split('labels();refresh();')[0]+`
const t=10000;
let rows=[{id:'239S',route:'3',trip:'x',vehicle:true,state:2,stampV:t},{id:'239S',route:'3',trip:'x',a:t+26},{id:'248S',route:'3',trip:'x',a:t+120}];
let a=build(rows,t);assert.equal(a.length,1);assert.equal(a[0].from,'238');assert.deepEqual(pos(a[0],t+26),points['239']);assert.equal(build([],t).length,0);assert.equal(build(rows.slice(1),t).length,0);assert.equal(build(rows,t+1000).length,0);console.log(ids.length,paths.length,paths.flatMap(p=>p.ids).filter(v=>!points[v]),'pass')
`,{location:{hostname:'localhost'},document:{getElementById:()=>mock},Option:class{},innerWidth:390,innerHeight:844,devicePixelRatio:3,addEventListener(){},assert,console})
