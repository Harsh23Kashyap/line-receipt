import fs from 'node:fs';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {transform,classify} from './site/receipt.mjs';
const full=JSON.parse(fs.readFileSync('analysis/primary.json'));
const projection=JSON.parse(fs.readFileSync('site/data.json'));
const bases=new Map(projection.cases.map(c=>[c.id,c]));
assert.equal(projection.rows.length,1536);
for(let i=0;i<full.rows.length;i++) {
 const r=full.rows[i],p=projection.rows[i];assert.equal(r.id,p.id);
 for(const arm of ['source','candidate']) {
  const code=transform(bases.get(p.case).lines,p.sites,arm==='candidate');
  assert.equal(code,r[arm].code,r.id+'/'+arm);
  assert.equal(crypto.createHash('sha256').update(code).digest('hex'),p[arm].sha256);
 }
}
assert.equal(projection.rows.filter(r=>classify(r.source)==='drift').length,107);
assert.equal(projection.rows.filter(r=>classify(r.source)==='unverified').length,73);
assert.equal(projection.rows.filter(r=>classify(r.candidate)==='aligned').length,1536);
console.log('All 3,072 browser reconstruction strings and hashes match scientific outputs.');
