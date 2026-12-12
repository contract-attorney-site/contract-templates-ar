(function(){
var K='ac_favs_v1';
function read(){try{return JSON.parse(localStorage.getItem(K)||'[]')}catch(e){return[]}}
function write(a){try{localStorage.setItem(K,JSON.stringify(a))}catch(e){}}
function sync(){
  var f=read();
  document.querySelectorAll('[data-fav]').forEach(function(b){
    var on=f.indexOf(b.getAttribute('data-fav'))>-1;
    b.classList.toggle('is-on',on);
    b.setAttribute('aria-pressed',on?'true':'false');
    var t=b.querySelector('.fav-txt'); if(t) t.textContent=on?'في المفضلة':'المفضلة';
    var ic=b.querySelector('.fav-ic'); if(ic) ic.textContent=on?'\u2665':'\u2661';
  });
  document.querySelectorAll('.fav-count').forEach(function(c){c.textContent=f.length;c.hidden=!f.length;});
  document.dispatchEvent(new CustomEvent('ac:favs',{detail:f}));
}
function toggle(slug){var f=read(),i=f.indexOf(slug);if(i>-1)f.splice(i,1);else f.push(slug);write(f);sync();}
document.addEventListener('click',function(e){
  var fav=e.target.closest('[data-fav]');
  if(fav){e.preventDefault();toggle(fav.getAttribute('data-fav'));return;}
  var cp=e.target.closest('[data-copy-text]');
  if(cp){
    var src=document.getElementById('contract-fulltext')||document.querySelector('main');
    var txt=src?src.innerText.replace(/\n{3,}/g,'\n\n'):'';
    var done=function(){var o=cp.textContent;cp.textContent='تم النسخ ✓';setTimeout(function(){cp.textContent=o;},1600);};
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(done,function(){});}
    else{var ta=document.createElement('textarea');ta.value=txt;document.body.appendChild(ta);ta.select();try{document.execCommand('copy');done();}catch(err){}document.body.removeChild(ta);}
    return;
  }
  var pr=e.target.closest('[data-print]');
  if(pr){e.preventDefault();window.print();return;}
});
window.ACFav={list:read,remove:function(s){write(read().filter(function(x){return x!==s}));sync();},toggle:toggle,sync:sync};
if(document.readyState!=='loading')sync();else document.addEventListener('DOMContentLoaded',sync);
})();

/* The inline page script only turns #ac-tocbar on while the clause index straddles the header line
   (r.top<hb && r.bottom>hb). header.top scrolls away, so hb goes negative and the bar almost never
   appears on a phone. Re-sync after it: show the bar once the index has scrolled above the visible
   top line (header bottom, or 0 when the header is gone), and keep it on to the end of the page. */
(function(){
  var toc=document.querySelector('ul.clauses');
  if(!toc) return;
  var bar=document.getElementById('ac-tocbar');
  if(!bar) return;
  var hdr=document.querySelector('header.top');
  var raf=0;
  function apply(){
    raf=0;
    var line=0;
    if(hdr){ var hb=hdr.getBoundingClientRect().bottom; if(hb>0) line=Math.round(hb); }
    var show=toc.getBoundingClientRect().bottom<line;
    if(bar.classList.contains('on')!==show) bar.classList.toggle('on',show);
    if(show) bar.style.top=line+'px';
  }
  function onScroll(){ if(raf) return; raf=requestAnimationFrame(apply); }
  window.addEventListener('scroll',onScroll,{passive:true});
  window.addEventListener('resize',onScroll,{passive:true});
  window.addEventListener('load',onScroll);
  onScroll();
})();

/* A closed <details> renders only its summary, so the printed contract came out without the
   contract-data and parties tables that sit inside the folds. Open every closed fold for the
   print, then close back exactly the ones we opened (a fold the reader opened stays open). */
(function(){
  var opened=null;
  function openAll(){
    if(opened) return;
    var ds=document.querySelectorAll('details:not([open])');
    if(!ds.length) return;
    opened=[];
    for(var i=0;i<ds.length;i++){opened.push(ds[i]);ds[i].open=true;}
  }
  function restore(){
    if(!opened) return;
    for(var i=0;i<opened.length;i++)opened[i].open=false;
    opened=null;
  }
  window.addEventListener('beforeprint',openAll);
  window.addEventListener('afterprint',restore);
  /* the page's own print button calls window.print() straight away, so open the folds before it */
  document.addEventListener('click',function(e){
    var b=e.target.closest&&e.target.closest('[data-print]');
    if(b) openAll();
  },true);
})();

/* ===== ARABICCONTRACTS batch 3c =====
   #related-h ("عقود ذات صلة") carries an inline style with
   font-size:15px!important, which no stylesheet can override, so the related
   contracts heading renders smaller than the h3s beneath it. Lift it to h2
   level here. */
(function () {
  function fix() {
    var h = document.getElementById('related-h');
    if (!h) return;
    h.style.setProperty('font-size', '24px', 'important');
    h.style.setProperty('line-height', '1.4', 'important');
  }
  if (document.readyState !== 'loading') fix();
  else document.addEventListener('DOMContentLoaded', fix);
  window.addEventListener('beforeprint', fix);
})();

/* ===== 2026-12-10 — إخفاء شريط التحميل الثابت لما كتلة آخر الصفحة تدخل الشاشة =====
   عشان مايبقاش فيه صفّين أزرار Word/PDF متطابقين فى نفس الشاشة.
   opacity مش display: مفيش reflow ولا قفزة. لو .ac-dl--end مش موجود بيخرج بهدوء.
   CSS المرافق: html[data-end-inview] ... .ac-dl:not(.ac-dl--end){opacity:0} */
(function () {
  'use strict';
  try {
    var end = document.querySelector('.ac-dl--end');
    if (!end || !('IntersectionObserver' in window) || !window.matchMedia) return;
    var mq = window.matchMedia('(min-width:980px)');
    var io = null;
    function onEntries(entries) {
      var vis = entries[0] && entries[0].isIntersecting;
      if (vis) document.documentElement.setAttribute('data-end-inview', '');
      else document.documentElement.removeAttribute('data-end-inview');
    }
    function start() {
      if (io) return;
      io = new IntersectionObserver(onEntries, { threshold: 0 });
      io.observe(end);
    }
    function stop() {
      if (io) { io.disconnect(); io = null; }
      document.documentElement.removeAttribute('data-end-inview');
    }
    function sync() { if (mq.matches) start(); else stop(); }
    if (mq.addEventListener) mq.addEventListener('change', sync);
    else if (mq.addListener) mq.addListener(sync);
    sync();
  } catch (e) { /* مفيش أى أثر على الصفحة */ }
})();

/* ===== 2026-12-10 — موبايل: إخفاء شريط التحميل الثابت #ac-dlbar لما كتلة آخر الصفحة تدخل الشاشة =====
   نفس منطق الديسكتوب، بس بسمة مستقلة (data-end-inview-m) عشان مسار الديسكتوب يفضل
   بايت-بايت زى ما هو ومايحصلش تعارض على نفس السمة.
   الشريط بيتحقن من dl-track.js، فمفيش اعتماد عليه هنا: الإخفاء كله بـCSS على
   html[data-end-inview-m] #ac-dlbar. الشريط ظاهر لحد 820px بس، فالسمة بتتحط فى نفس المدى.
   اللمس بيتقفل من CSS (pointer-events) والتاب أوردر بيتقفل من هنا بـinert على الشريط
   نفسه — inert مش بيأثر على الليّاوت ولا على قياس ارتفاع الشريط فى dl-track.js.
   لو .ac-dl--end مش موجود فى الصفحة بيخرج بهدوء. */
(function () {
  'use strict';
  try {
    var end = document.querySelector('.ac-dl--end');
    if (!end || !('IntersectionObserver' in window) || !window.matchMedia) return;
    var mq = window.matchMedia('(max-width:820px)');
    var io = null;
    function setInert(on) {
      var bar = document.getElementById('ac-dlbar');
      if (!bar || !('inert' in HTMLElement.prototype)) return;
      try { bar.inert = !!on; } catch (e) {}
    }
    function onEntries(entries) {
      var vis = entries[0] && entries[0].isIntersecting;
      if (vis) document.documentElement.setAttribute('data-end-inview-m', '');
      else document.documentElement.removeAttribute('data-end-inview-m');
      setInert(vis);
    }
    function start() {
      if (io) return;
      io = new IntersectionObserver(onEntries, { threshold: 0 });
      io.observe(end);
    }
    function stop() {
      if (io) { io.disconnect(); io = null; }
      document.documentElement.removeAttribute('data-end-inview-m');
      setInert(false);
    }
    function sync() { if (mq.matches) start(); else stop(); }
    if (mq.addEventListener) mq.addEventListener('change', sync);
    else if (mq.addListener) mq.addListener(sync);
    sync();
  } catch (e) { /* مفيش أى أثر على الصفحة */ }
})();
(function () {
  'use strict';
  try {
    var grid = document.getElementById('grid');
    if (!grid) return;
    var chips = document.querySelector('.chips');
    function unwrap() {
      if (!chips) return;
      /* v25: تخطيط الشيبس ملك الـCSS — السكربت ما بيكتبش flex-wrap ولا overflow ولا height */
      for (var i = 0; i < chips.children.length; i++) {
        var c = chips.children[i];
        if (c.classList && c.classList.contains('ac-chips-more')) { c.style.setProperty('display', 'none', 'important'); continue; }
        c.style.removeProperty('display');
        c.style.setProperty('flex', '0 0 auto', 'important');
        c.style.setProperty('white-space', 'nowrap', 'important');
      }
    }
    unwrap(); setTimeout(unwrap, 250); setTimeout(unwrap, 800); setTimeout(unwrap, 1600);
    window.addEventListener('resize', function () { setTimeout(unwrap, 320); }, { passive: true });
    var arD = ['٠','١','٢','٣','٤','٥','٦','٧','٨','٩'];
    function toAr(s) { return String(s).replace(/[0-9]/g, function (d) { return arD[+d]; }); }
    function total() {
      var chip = document.querySelector('.chips .chip[data-c="\u0627\u0644\u0643\u0644"]') || document.querySelector('.chips .chip');
      var mc = chip && /([0-9\u0660-\u0669][0-9\u0660-\u0669,]*)/.exec(chip.textContent || '');
      if (mc) return mc[1].replace(/[,]/g, '');
      var hc = document.getElementById('homecount');
      var m = hc && /([0-9\u0660-\u0669][0-9\u0660-\u0669,٬]*)/.exec(hc.textContent || '');
      if (m) return m[1].replace(/[,٬]/g, '');
      var sh = document.getElementById('shown');
      var m2 = sh && /من\s*([0-9\u0660-\u0669][0-9\u0660-\u0669,٬]*)/.exec(sh.textContent || '');
      return m2 ? m2[1].replace(/[,٬]/g, '') : null;
    }
    var hero = document.querySelector('.hero2');
    function paintCount() {
      var n = total();
      if (!hero || !n) return;
      var box = hero.querySelector('.ac-count');
      if (!box) {
        box = document.createElement('p');
        box.className = 'ac-count';
        var h1 = hero.querySelector('h1');
        if (h1 && h1.parentNode) h1.parentNode.insertBefore(box, h1.nextSibling); else hero.appendChild(box);
      }
      var hcEl = document.getElementById('homecount');
      if (hcEl) {
        var hcTxt = hcEl.textContent || '';
        var nAscii = String(n);
        if (hcTxt && hcTxt.indexOf(nAscii) === -1) {
          hcEl.textContent = hcTxt.replace(/[0-9\u0660-\u0669][0-9\u0660-\u0669,]*/, nAscii);
        }
      }
      var html = '<b>' + String(n) + '</b> <span>نموذج مجاني — تحميل فورى بدون تسجيل</span>';
      if (box.innerHTML !== html) box.innerHTML = html;
    }
    paintCount(); setTimeout(paintCount, 1200); setTimeout(paintCount, 2500);
    var CAP = 240;
    function cap() {
      var more = document.getElementById('more');
      if (!more) return;
      if (grid.children.length >= CAP && !more.hidden) {
        more.hidden = true;
        more.style.setProperty('display', 'none', 'important');
        if (!document.getElementById('ac-catlink')) {
          var a = document.createElement('a');
          a.id = 'ac-catlink'; a.href = '/catalog.html';
          a.textContent = 'تصفح الكل — كل النماذج ←';
          more.parentNode.insertBefore(a, more.nextSibling);
        }
      }
    }
    if ('MutationObserver' in window) { try { new MutationObserver(cap).observe(grid, { childList: true }); } catch (e) {} }
    cap();
  } catch (e) {}
})();

/* عدّاد المشاهدات: الرقم كان بيفضل "..." للأبد لأن مفيش حاجة بتكتبه.
   بيقرا TOTAL من GoatCounter (نفس الخدمة اللى الموقع بيستخدمها أصلًا)، مرة كل ساعة،
   وبيحجز عرض الرقم قبل ما يجى عشان مفيش انزياح، ولو الطلب فشل السطر بيتخفى.
   وعلى الصفحات اللى قاعدة font-size:0 بتاعة فوتر الفواصل بتخفى العنوان، بيتلف فى span بمقاس. */
(function(){var e=document.getElementById('vc');if(!e)return;var p=e.parentElement;if(!p)return;
try{var cs=window.getComputedStyle(p);
 if(parseFloat(cs.fontSize)===0){
  for(var i=0;i<p.childNodes.length;i++){var n=p.childNodes[i];
   if(n.nodeType===3&&n.textContent.replace(/\s/g,'')!==''){
     var w=document.createElement('span');w.style.cssText='font-size:13px;color:#D7E0EE';
     p.insertBefore(w,n);w.appendChild(n);break;}}}
}catch(x){}
function set(t){e.textContent=t;}
var c=null;try{c=sessionStorage.getItem('vc_n');}catch(x){}
if(c){set(c);return;}
e.style.minWidth='52px';
function hide(){p.style.display='none';}
if(!window.fetch){hide();return;}
fetch('https://mashroo1.goatcounter.com/counter/TOTAL.json',{mode:'cors'})
 .then(function(r){if(!r.ok)throw 0;return r.json();})
 .then(function(d){var n=d&&(d.count||d.count_unique);if(!n||n==='0')throw 0;set(n);try{sessionStorage.setItem('vc_n',n);}catch(x){}})
 .catch(hide);})();
