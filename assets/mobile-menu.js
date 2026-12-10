(function(){
  function init(){
    var hdr=document.querySelector('header');
    if(!hdr) return;
    var nav=hdr.querySelector('nav')||hdr.querySelector('.nav');
    if(!nav||nav.querySelector('a')===null) return;
    var btn=hdr.querySelector('.menu-btn');
    if(!btn){
      btn=document.createElement('button');
      btn.className='menu-btn'; btn.type='button';
      btn.setAttribute('aria-label','القائمة'); btn.setAttribute('aria-expanded','false');
      btn.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>';
      var bar=hdr.querySelector('.bar')||hdr.firstElementChild||hdr;
      bar.appendChild(btn);
    }
    if(!nav.__mbCloned){
      var navC=nav.cloneNode(true); nav.parentNode.replaceChild(navC,nav); nav=navC; nav.__mbCloned=1;
      var btnC=btn.cloneNode(true); btn.parentNode.replaceChild(btnC,btn); btn=btnC;
    }
    // إغلاق القائمة افتراضيًا بشكل قاطع (inline !important يتغلب على أي ورقة أنماط)
    var MQ=window.matchMedia('(max-width:860px)');
    function shut(){if(MQ.matches){nav.style.setProperty('display','none','important');nav.setAttribute('data-open','false');}else{nav.style.removeProperty('display');nav.removeAttribute('data-open');}}
    function open(){nav.style.setProperty('display','flex','important');nav.setAttribute('data-open','true');}
    shut(); MQ.addEventListener?MQ.addEventListener('change',shut):window.addEventListener('resize',shut);
    function setH(){document.documentElement.style.setProperty('--hdr-h',hdr.offsetHeight+'px');}
    setH(); window.addEventListener('resize',setH);
    btn.addEventListener('click',function(e){
      e.stopPropagation();
      var isOpen=nav.getAttribute('data-open')==='true';
      if(isOpen){shut();}else{open();}
      lock(!isOpen);
      btn.setAttribute('aria-expanded',isOpen?'false':'true');
      setH();
    });
    nav.addEventListener('click',function(e){
      if(e.target.tagName==='A'){shut();btn.setAttribute('aria-expanded','false');lock(false);}
    });
    document.addEventListener('click',function(e){
      if(nav.getAttribute('data-open')==='true'&&!nav.contains(e.target)&&e.target!==btn){shut();btn.setAttribute('aria-expanded','false');lock(false);}
    });
  }

  // منع تمرير الخلفية عند فتح القائمة
  function lock(on){document.documentElement.classList.toggle('is-locked',on);}
  // صورة بديلة مولَّدة لأي غلاف يفشل تحميله
  document.querySelectorAll('.card .thumb img').forEach(function(img){
    img.addEventListener('error',function(){
      var t=img.closest('.card'); var h=t?t.querySelector('h3'):null;
      var d=document.createElement('span'); d.className='cover-fallback'; d.textContent=h?h.textContent:(document.documentElement.lang==='en'?'Contract':'عقد');
      img.replaceWith(d);
    });
  });
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init); else init();
})();

/* GA4 — Google Analytics 4 (real visitors) */
(function(){var ID='G-B74GCS4F54';if(document.getElementById('ga4tag'))return;var s=document.createElement('script');s.id='ga4tag';s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.appendChild(s);window.dataLayer=window.dataLayer||[];window.gtag=window.gtag||function(){window.dataLayer.push(arguments)};gtag('js',new Date());gtag('config',ID);})();

/* تكديس جداول العقود على الموبايل: يضيف اسم العمود فوق كل خلية في الجداول 3 أعمدة أو أكتر */
(function(){
document.querySelectorAll('main table').forEach(function(tb){
  var rows=tb.rows; if(!rows.length) return;
  if(!tb.tHead){ var th=document.createElement('thead'); th.appendChild(rows[0]); tb.insertBefore(th,tb.firstChild); rows=tb.rows; }
  var hd=tb.tHead.rows[0]; var head=[];
  for(var i=0;i<hd.cells.length;i++){
    var hc=hd.cells[i]; var txt=hc.textContent.trim(); var sp=hc.colSpan||1;
    for(var s=0;s<sp;s++) head.push(txt);
  }
  var maxc=0; for(var r=0;r<rows.length;r++) maxc=Math.max(maxc,rows[r].cells.length);
  if(maxc<2) return;
  tb.setAttribute('data-stack','1');
  var twoCol=(maxc===2);
  for(var r=0;r<rows.length;r++){ var row=rows[r];
    if(row.parentNode&&row.parentNode.tagName==='THEAD') continue;
    var ftext=row.cells[0]?row.cells[0].textContent.replace(/\u00a0/g,'').trim():'';
    for(var c=0;c<row.cells.length;c++){ var cell=row.cells[c];
      if((cell.colSpan||1)>1){ continue; }
      if(!cell.textContent.replace(/\u00a0/g,'').trim()){ cell.setAttribute('data-empty','1'); continue; }
      if(twoCol){ cell.setAttribute('data-label',''); if(c===0){ cell.setAttribute('data-rowhead','1'); cell.style.fontWeight='700'; } continue; }
      cell.setAttribute('data-label', (head[c]||'').replace(/[.\u00b7_\u2026]{2,}/g,' ').replace(/\s+/g,' ').replace(/[\s\/\-\u2013\u2014,]+$/,'').trim());
    }
  }
});
})();
/* ============================================================================
   حزمة المكتبة القانونية — تُلصق في نهاية assets/mobile-menu.js
   (١) لينك /legal/ في الفوتر على كل الصفحات
   (٢) إصلاح فواصل الفوتر على الموبايل: كانت النقطة (·) بتقع في سطر لوحدها
   لا تلمس أي markup ثابت · idempotent · آمنة لو مفيش <footer>
   ============================================================================ */
(function () {
  var MOBILE_MAX = 640;

  function addLegalLink(f) {
    if (document.documentElement.lang === 'en') return;   /* مكتبة عربية: مش بنوعد بيها عميل إنجليزى */
    if (f.querySelector('[data-lh-legal]')) return;
    var p = document.createElement('p');
    p.setAttribute('data-lh-legal', '');
    p.style.cssText = 'margin:10px 0 0;font-size:14px;font-weight:600';
    var a = document.createElement('a');
    a.href = '/legal/';
    a.textContent = 'المكتبة القانونية: أحكام ودفوع ومرافعات وصيغ دعاوى';
    p.appendChild(a);
    (f.querySelector('.wrap') || f).appendChild(p);
  }

  /* يفك باراجراف اللينكات: يحوّل كل text node لـspan (أو يشيله لو مجرد فاصل)
     ويحوّل الباراجراف لـflex-wrap عشان مفيش فاصل يقع لوحده */
  function normalizeLinkRow(f) {
    var ps = f.querySelectorAll('p');
    for (var i = 0; i < ps.length; i++) {
      var p = ps[i];
      if (p.classList.contains('lh-links')) continue;
      if (p.querySelector('a[data-lh-legal]')) continue;
      var links = p.querySelectorAll('a');
      if (links.length < 5) continue;
      var nodes = Array.prototype.slice.call(p.childNodes);
      var seenSep = false;
      for (var j = 0; j < nodes.length; j++) {
        var n = nodes[j];
        if (n.nodeType === 3) {
          if (n.nodeValue.indexOf('\u00b7') > -1) seenSep = true;
          var t = n.nodeValue.replace(/\u00b7/g, '').replace(/\s+/g, ' ').trim();
          if (!t) {
            p.removeChild(n);
          } else {
            var s = document.createElement('span');
            s.textContent = t;
            p.replaceChild(s, n);
          }
        }
      }
      if (!seenSep) continue;
      p.classList.add('lh-links');
    }
  }

  function injectCss() {
    if (document.getElementById('lh-footer-css')) return;
    var st = document.createElement('style');
    st.id = 'lh-footer-css';
    st.textContent =
      'footer p.lh-links{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:6px 4px}' +
      'footer p.lh-links>*{flex:0 0 auto!important;width:auto!important;display:inline-block!important}' +
      'footer p.lh-links>*{white-space:nowrap}' +
      'footer p.lh-links>*:not(:last-child)::after{content:"\u00b7";margin:0 7px;opacity:.55}' +
      '@media (max-width:640px){' +
        'footer p.lh-links{gap:0 2px;line-height:1.95}' +
        'footer p.lh-links>*:not(:last-child)::after{margin:0 5px}' +
      '}';
    (document.head || document.documentElement).appendChild(st);
  }

  function run() {
    try {
      var f = document.querySelector('footer');
      if (!f) return;
      normalizeLinkRow(f);
      injectCss();
      addLegalLink(f);
    } catch (e) {}
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', run);
  } else {
    run();
  }
})();

/* ===== ARABICCONTRACTS page-title landmark fix (batch 4b) =====
   The skip link is static markup (<a class="skip" href="#main">) and the h1
   sits outside <main>, so "skip to content" jumps past the page title and the
   main landmark has no accessible name. Fix at runtime instead of editing the
   template on every page. No-op when a page has no h1 or no #main. */
(function () {
  function fix() {
    var h1 = document.querySelector('h1');
    if (!h1) return;
    if (!h1.id) h1.id = 'page-title';
    var links = document.querySelectorAll('a.skip, a.skip-link, a[href="#main"]');
    for (var i = 0; i < links.length; i++) {
      if (links[i].getAttribute('href') === '#main') links[i].setAttribute('href', '#' + h1.id);
    }
    var m = document.getElementById('main');
    if (m && !m.getAttribute('aria-label') && !m.getAttribute('aria-labelledby')) {
      m.setAttribute('aria-labelledby', h1.id);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fix);
  else fix();
  window.addEventListener('load', fix);
})();
