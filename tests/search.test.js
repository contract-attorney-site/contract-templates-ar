// Search logic test: run with `node tests/search.test.js` from the repo root.
// Mirrors the inline norm/strip/match logic of index.html and asserts key queries.
const fs=require('fs');
const html=fs.readFileSync(__dirname+'/../index.html','utf8');
function norm(x){return(x||'').toLowerCase().replace(/[ً-ْٰـ]/g,'').replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه')}
function variants(t){var v=[t];['وال','بال','كال','لل','ال','و','ب','ل','ك','ف'].forEach(function(p){if(t.indexOf(p)==0&&t.length-p.length>=3)v.push(t.slice(p.length))});return v}
const cards=[...html.matchAll(/<article class="card"[^>]*>/g)].map(m=>{var a=m[0];var g=k=>{var r=a.match(new RegExp(k+'="([^"]*)"'));return r?r[1]:''};return{s:g('data-s'),syn:g('data-syn'),cat:g('data-cat')}});
function search(q){var tk=norm(q.trim()).split(/\s+/).filter(Boolean).map(variants);return cards.filter(c=>{var hay=norm((c.s||'')+' '+(c.syn||''));return !tk.length||tk.every(vs=>vs.some(v=>hay.indexOf(v)>-1))}).length}
let fail=0;
function ok(name,got,want){var pass=want(got);if(!pass)fail++;console.log((pass?'PASS':'FAIL')+' '+name+' -> '+got)}
ok('وكالة finds agency/brokerage templates',search('وكالة'),n=>n>=2);
ok('توكيل same group',search('توكيل'),n=>n>=2);
ok('وكيل same group',search('وكيل'),n=>n>=2);
ok('وساطة brokerage',search('وساطة'),n=>n>=2);
ok('لايجار prefix ل stripped',search('لايجار'),n=>n>=1);
ok('الايجار prefix ال stripped',search('الايجار'),n=>n>=1);
ok('بيع not over-stripped',search('بيع'),n=>n>=1);
ok('مقاولات synonym',search('مقاولات'),n=>n>=1);
ok('nonsense returns 0',search('ززززز'),n=>n===0);
if(fail){console.error(fail+' failing');process.exit(1)}
console.log('all search tests passed');
