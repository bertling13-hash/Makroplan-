/* Run: node --test regional-offers-cache.test.cjs
 * Set MAKROPLAN_HTML to select another local single-file build.
 * Synthetic fixtures only; no real user data or network requests.
 */
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const file = process.env.MAKROPLAN_HTML || path.join(__dirname, 'MakroPlan_3.1.0-beta.1-dev.3.html');
const html = fs.readFileSync(file, 'utf8');
const match = html.match(/const embeddedModules=(\{[^\n]*\});/);
assert.ok(match, 'Embedded module map missing');
const modules = JSON.parse(match[1]);
const context = { module: { exports: {} }, URL, TextDecoder, TextEncoder };
vm.runInNewContext(modules['regional-offers.js'], context);
const api = context.module.exports;
const now = Date.parse('2026-01-01T12:00:00.000Z');
const source = 'https://example.invalid/offers';
const states = Object.fromEntries(api.markets.map(m => [m, 'complete']));
const parse = (line, origin) => [{store:'REWE',name:line,milli:1000,unit:'kg',cents:100,origin}];
const fixture = {format:2,version:1,source,at:now,generatedAt:now,provider:'Test provider',raw:'Test item',states,complete:true};
const decode = (changes = {}) => api.decode(JSON.stringify({...fixture,...changes}), source, now, parse);
test('current cache round trip', () => { const c=decode(); assert.equal(c.version,1); assert.equal(c.complete,true); assert.equal(c.offers.length,1); assert.equal(api.decode(api.encode(c),source,now,parse).provider,'Test provider'); });
test('legacy cache without format remains readable', () => { const {format,version,generatedAt,provider,...old}=fixture; assert.equal(api.decode(JSON.stringify(old),source,now,parse).version,0); });
test('version 0 cache remains readable with unknown freshness', () => {const c=decode({version:0});assert.equal(c.version,0);assert.equal(api.freshness(c,now),'unknown');});
test('unknown version is rejected, never downgraded', () => {for(const version of [2,'1',null,undefined]) assert.throws(()=>decode({version}), /Cache-Feed-Version/);});
test('unknown format is ignored', () => assert.equal(decode({format:3}),null));
test('invalid retrieval times ignored', () => {for(const at of [-1,now+300001,now+0.5,'1',null])assert.equal(decode({at}),null);});
test('invalid provider timestamps rejected', () => {for(const generatedAt of [-1,now+300001,now+0.5,'1',null])assert.throws(()=>decode({generatedAt}),/Cache-Metadaten/);});
test('invalid provider rejected', () => assert.throws(()=>decode({provider:' '}),/Cache-Metadaten/));
test('invalid coverage rejected', () => {assert.throws(()=>decode({complete:'true'}),/Cache-Marktabdeckung/);assert.throws(()=>decode({states:[]}),/Cache-Marktabdeckung/);});
test('another source cannot restore old data', () => assert.equal(decode({source:'https://other.invalid/offers'}),null));
test('partial snapshot preserves complete offline cache', () => {const old=decode();const next=decode({complete:false,states:{REWE:'partial'},raw:'Another item'});const p=api.snapshotPolicy(next,old);assert.equal(p.persist,false);assert.equal(p.offers.length,2);});
test('freshness expires after 30 minutes', () => assert.equal(api.freshness(decode(),now+1800001),'stale'));
