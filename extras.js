/* store extras: synonyms, typo-tolerant search, favorites, recently viewed, back-to-top, search URL sync. No external calls; localStorage only. */
(function(){
var AR=document.documentElement.lang=='ar';
var T=AR?{save:'حفظ',saved:'محفوظ',fav:'المفضلة',recent:'شاهدتها مؤخرا',top:'أعلى',favonly:'المحفوظة فقط'}:{save:'Save',saved:'Saved',fav:'Favorites',recent:'Recently viewed',top:'Top',favonly:'Saved only'};
function ls(k,v){try{if(v===undefined)return JSON.parse(localStorage.getItem(k)||'[]');localStorage.setItem(k,JSON.stringify(v))}catch(e){return []}}
var K='ca-'+(AR?'ar':'en');
// back to top
var b=document.createElement('button');b.type='button';b.className='totop';b.textContent=T.top;b.hidden=true;b.setAttribute('aria-label',T.top);
b.onclick=function(){window.scrollTo({top:0,behavior:'smooth'})};document.body.appendChild(b);
window.addEventListener('scroll',function(){b.hidden=window.scrollY<600},{passive:true});
// external payhip links open in a new tab
document.querySelectorAll('a[href^="https://payhip.com"]').forEach(function(a){a.target='_blank';a.rel='noopener'});
// product page: remember visit
var path=location.pathname.split('/').pop();
var grid=document.getElementById('grid');
if(!grid){if(path&&path!='not-fit.html'){var h=document.querySelector('h1');var r=ls(K+'-recent').filter(function(x){return x.u!=path});r.unshift({u:path,t:h?h.textContent:path});ls(K+'-recent',r.slice(0,5))}return}
var q=document.getElementById('q'),cards=[].slice.call(grid.querySelectorAll('.card'));
// synonyms appended to the search index of each card
var SY=AR?[['إيجار','ايجار استئجار استاجار تأجير تاجير ايجارات'],['بيع','شراء تمليك مبايعة'],['عمل','توظيف وظيفة موظف'],['سرية','عدم إفصاح عدم افصاح nda'],['مستقل','فريلانس freelance'],['شراكة','شريك مشاركة'],['وسيط','سمسرة عمولة'],['وكالة','توكيل وكيل تمثيل وساطة سمسرة'],['مقاولات','مقاول مقاولة بناء تشييد إنشاءات']]
:[['rent','lease rental tenant landlord'],['sale','sell buy purchase'],['work','employment job employee'],['non-disclosure','nda confidentiality'],['freelance','freelancer contractor'],['partner','partnership'],['broker','commission agent']];
cards.forEach(function(c){var o=(c.dataset.s||'')+' '+(c.dataset.syn||''),s=c.dataset.syn||'';SY.forEach(function(p){var g=(p[0]+' '+p[1]).split(' '),add=g.join(' ');if(g.some(function(t){return o.indexOf(t)>-1})&&s.indexOf(add)<0)s=(s?s+' ':'')+add});c.dataset.syn=s});
// typo tolerance: only when nothing matched
function lev1(a,w){if(Math.abs(a.length-w.length)>1)return false;if(w.indexOf(a)==0)return true;var i=0,j=0,e=0;while(i<a.length&&j<w.length){if(a[i]==w[j]){i++;j++;continue}if(++e>1)return false;if(a.length>w.length)i++;else if(a.length<w.length)j++;else{i++;j++}}return e+(a.length-i)+(w.length-j)<=1}
var none=document.getElementById('none');
q.addEventListener('input',function(){
 var s=q.value.trim().toLowerCase();
 if(s&&cards.every(function(c){return c.hidden})){var tk=s.split(/\s+/).filter(function(t){return t.length>2});if(tk.length){var n=0;cards.forEach(function(c){var ws=((c.dataset.s||'')+' '+(c.dataset.syn||'')).split(/\s+/);var ok=tk.every(function(t){return ws.some(function(w){return lev1(t,w)})});if(ok&&(c.dataset.cat==cat||cat=='All'||cat=='الكل')){c.hidden=false;n++}});if(n&&none)none.hidden=true}}
 var u=new URL(location);if(s)u.searchParams.set('q',q.value.trim());else u.searchParams.delete('q');history.replaceState(null,'',u)});
if(q.value)q.dispatchEvent(new Event('input'));
// favorites
var fv=ls(K+'-fav');
function paint(c){var f=c.querySelector('.fav'),on=fv.indexOf(c.querySelector('a.btn').getAttribute('href'))>-1;f.textContent=on?'\u2605 '+T.saved:'\u2606 '+T.save;f.setAttribute('aria-pressed',on)}
cards.forEach(function(c){var a=c.querySelector('a.btn');if(!a)return;var f=document.createElement('button');f.type='button';f.className='fav';f.onclick=function(){var h=a.getAttribute('href'),i=fv.indexOf(h);if(i>-1)fv.splice(i,1);else fv.push(h);ls(K+'-fav',fv);cards.forEach(paint);if(fo.checked)filt()};c.appendChild(f);paint(c)});
var lab=document.createElement('label');lab.className='favonly';var fo=document.createElement('input');fo.type='checkbox';lab.appendChild(fo);lab.appendChild(document.createTextNode(' '+T.favonly));
var sb=document.querySelector('.sortbar');(sb||grid.parentNode).insertBefore(lab,sb?null:grid);
function filt(){cards.forEach(function(c){var a=c.querySelector('a.btn');if(fo.checked&&(!a||fv.indexOf(a.getAttribute('href'))<0))c.hidden=true});if(!fo.checked)q.dispatchEvent(new Event('input'))}
fo.onchange=function(){if(fo.checked)filt();else{var ch=document.querySelector('.chip.on');if(ch)ch.click()}};
// recently viewed
var vis=[].map.call(document.querySelectorAll('.card:not(.hx) .dlink'),function(a){return a.getAttribute('href')});var rv=ls(K+'-recent').filter(function(x){return vis.indexOf(x.u)>-1});if(rv.length){var s=document.createElement('section');s.className='recent';s.innerHTML='<h2></h2><ul></ul>';s.querySelector('h2').textContent=T.recent;rv.forEach(function(x){var li=document.createElement('li'),a=document.createElement('a');a.href=x.u;a.textContent=x.t;li.appendChild(a);s.querySelector('ul').appendChild(li)});grid.parentNode.insertBefore(s,grid.nextSibling)}
})();

/* sticky buy bar (mobile) + refund line style */
(function(){
  var st=document.createElement('style');
  st.textContent='.refl{font-size:.88rem;color:#4a4a4a;margin:.6rem 0 0;line-height:1.7}.refl a{color:#0a234c;text-decoration:underline}.prevtop{margin:.4rem 0 1rem}'+
  '.sbuy{display:none}@media(max-width:640px){.sbuy{position:fixed;inset-inline:0;bottom:64px;z-index:40;display:flex;align-items:center;justify-content:space-between;gap:12px;background:#0a234c;color:#fff;padding:8px 14px;border-top:2px solid #c9a227;transform:translateY(140%);transition:transform .2s}.sbuy.on{transform:none}.sbuy b{font-size:1.1rem}.sbuy a{background:#c9a227;color:#0a234c;font-weight:800;text-decoration:none;padding:.55rem 1.3rem;border-radius:10px}}';
  document.head.appendChild(st);
  var panel=document.querySelector('.panel .row .btn[href*="payhip.com"]');
  if(!panel)return;
  var bar=document.createElement('div');bar.className='sbuy';bar.setAttribute('aria-hidden','true');
  bar.innerHTML='<b>5 دولار</b><a href="'+panel.getAttribute('href')+'" rel="noopener" tabindex="-1">اشترِ الآن</a>';
  document.body.appendChild(bar);
  function chk(){var r=panel.getBoundingClientRect();bar.classList.toggle('on',r.bottom<0)}
  addEventListener('scroll',chk,{passive:true});chk();
})();
