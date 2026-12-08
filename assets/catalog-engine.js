(function(){
var g=document.getElementById('grid');if(!g)return;
var cards=[].slice.call(g.querySelectorAll('.card'));
var q=document.getElementById('q'),sort=document.getElementById('sort'),
    desc=document.getElementById('catdesc'),none=document.getElementById('none'),
    cnt=document.getElementById('catcount'),more=document.getElementById('more'),
    shown=document.getElementById('shown'),
    chips=[].slice.call(document.querySelectorAll('.chip[data-c]')),
    kindChip=document.querySelector('.chip[data-kind]');
var cur='الكل',curKind='',STEP=48,limit=STEP;
if(0)cnt.textContent='('+cards.length+')';
chips.forEach(function(b){var k=b.getAttribute('data-c');var n=0;
cards.forEach(function(c){if(k==='الكل'||c.getAttribute('data-cat')===k)n++;});
b.textContent=k+' ('+n+')';});
if(kindChip){var kn=cards.filter(function(c){return c.getAttribute('data-kind')==='contract'}).length;
kindChip.textContent='عقود ('+kn+')';}
function apply(){
var term=(q&&q.value||'').trim().toLowerCase(),vis=0,shownN=0;
cards.forEach(function(c){
  var ok=(cur==='الكل'||c.getAttribute('data-cat')===cur);
  if(ok&&curKind){ok=c.getAttribute('data-kind')===curKind;}
  if(ok&&term){var hay=((c.getAttribute('data-syn')||'')+' '+(c.getAttribute('data-s')||'')+' '+(c.querySelector('h3')||{}).textContent).toLowerCase();ok=hay.indexOf(term)>-1;}
  if(ok){vis++;if(shownN<limit){c.hidden=false;shownN++;}else{c.hidden=true;}}
  else{c.hidden=true;}
});
var label=curKind?'عقود':(cur==='الكل'?'كل النماذج':cur);
if(desc){desc.textContent=label+' — '+vis+(curKind?' عقدًا':' نموذج');desc.hidden=(cur==='الكل'&&!curKind&&!(q&&q.value));}
if(none)none.hidden=vis>0;
if(more){more.hidden=shownN>=vis;more.textContent='شوف المزيد ('+(vis-shownN)+' متبقي)';}
if(shown)shown.textContent=shownN&&vis?'ظاهر '+shownN+' من '+vis:'';}
chips.forEach(function(b){b.addEventListener('click',function(){
chips.forEach(function(x){x.classList.remove('on')});b.classList.add('on');cur=b.getAttribute('data-c');
if(cur==='الكل'&&kindChip)kindChip.classList.remove('on'),curKind='';
limit=STEP;apply();});});
if(kindChip){kindChip.addEventListener('click',function(){
var on=kindChip.classList.toggle('on');
if(on){chips.forEach(function(x){x.classList.remove('on')});var all=chips.filter(function(x){return x.getAttribute('data-c')==='الكل'})[0];if(all)all.classList.add('on');cur='الكل';}
curKind=on?'contract':'';limit=STEP;apply();});}
if(q)q.addEventListener('input',function(){limit=STEP;apply();});
if(more)more.addEventListener('click',function(){limit+=STEP;apply();});
if(sort)sort.addEventListener('change',function(){var v=sort.value,a=cards.slice();
a.sort(function(x,y){var nx=x.getAttribute('data-syn')||'',ny=y.getAttribute('data-syn')||'';
if(v==='a')return nx.localeCompare(ny,'ar');if(v==='z')return ny.localeCompare(nx,'ar');return 0;});
if(v==='n')a.reverse();a.forEach(function(c){g.appendChild(c)});limit=STEP;apply();});
apply();
try{var sp2=new URLSearchParams(location.search);var qp=sp2.get('q');if(qp&&q){q.value=qp;limit=cards.length;apply();}
if(sp2.get('kind')==='contract'&&kindChip){kindChip.classList.add('on');chips.forEach(function(x){x.classList.remove('on')});curKind='contract';limit=STEP;apply();}}catch(e){}
})();
