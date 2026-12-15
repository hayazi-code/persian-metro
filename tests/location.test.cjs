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
test('citywide parent-stop coverage matches confirmed crosswalk',()=>{const crossSource=fs.readFileSync(path.join(__dirname,'..','station-dot-crosswalk.js'),'utf8');const cross=JSON.parse(crossSource.split('window.MetroStationDotCrosswalk=')[1].trim().replace(/;$/,''));assert.equal(Object.keys(coords).length,495);assert.deepEqual(Object.keys(coords).sort(),Object.keys(cross).sort());for(const id of Object.keys(coords))assert.ok(cross[id].anchors.default,id)});
test('Clinton-Washington G',()=>assert.equal(nearest(coords,40.688089,-73.966839,20).id,'G35'));
test('Classon G',()=>assert.equal(nearest(coords,40.688873,-73.960070,15).id,'G34'));
test('Bronx',()=>assert.equal(nearest(coords,40.889248,-73.898583,20).id,'101'));
test('poor or invalid accuracy is not placed',()=>{assert.equal(nearest(coords,40.688089,-73.966839,800).reason,'accuracy');assert.equal(nearest(coords,40.688089,-73.966839,NaN).reason,'accuracy')});
test('outside the broad NYC region',()=>{assert.equal(nearest(coords,41,-74.5,10).reason,'outside');assert.equal(nearest(coords,42.3601,-71.0589,20).reason,'outside');assert.equal(nearest(coords,38.9072,-77.0369,20).reason,'outside')});
test('within region but without nearby station',()=>{assert.equal(nearest(coords,40.77,-73.75,20).reason,'range');assert.equal(nearest({},40.688,-73.966,20).reason,'range')});
test('high accuracy requested',()=>assert.match(source,/enableHighAccuracy:true/));

test('separate Church Avenue stations use their own IDs',()=>{assert.equal(nearest(coords,40.650527,-73.962982,20).id,'D28');assert.equal(nearest(coords,40.650843,-73.949575,20).id,'244')});
test('Brighton local stops',()=>{for(const id of ['D27','D29','D30'])assert.equal(nearest(coords,...coords[id],20).id,id)});
test('all five boroughs',()=>{for(const id of ['101','D28','701','201','S31'])assert.equal(nearest(coords,...coords[id],20).id,id)});
