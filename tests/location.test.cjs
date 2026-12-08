/* Run: node --test tests/location.test.cjs */
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const source=fs.readFileSync(path.join(__dirname,'..','creative.js'),'utf8');
const table=source.match(/ const coords=(\{[^\n]+\});/);
const helper=source.match(/ function nearestStation\([^\n]+/);
assert.ok(table && helper,'Location source must include table and pure helper');
const coords=JSON.parse(table[1]);
const nearest=vm.runInNewContext('('+helper[0].trim()+')');
test('citywide parent-stop coverage',()=>assert.ok(Object.keys(coords).length>=470));
test('Clinton-Washington G',()=>assert.equal(nearest(coords,40.688089,-73.966839,20).id,'G35'));
test('Classon G',()=>assert.equal(nearest(coords,40.688873,-73.960070,15).id,'G34'));
test('Bronx',()=>assert.equal(nearest(coords,40.889248,-73.898583,20).id,'101'));
test('poor or invalid accuracy is not placed',()=>{assert.equal(nearest(coords,40.688089,-73.966839,800).reason,'accuracy');assert.equal(nearest(coords,40.688089,-73.966839,NaN).reason,'accuracy')});
test('out-of-range and empty tables are not placed',()=>{assert.equal(nearest(coords,41,-74.5,10).reason,'range');assert.equal(nearest({},40.688,-73.966,20).reason,'range')});
test('high accuracy requested',()=>assert.match(source,/enableHighAccuracy:true/));
