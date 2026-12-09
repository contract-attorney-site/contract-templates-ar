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
      var d=document.createElement('span'); d.className='cover-fallback'; d.textContent=h?h.textContent:'عقد';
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
      cell.setAttribute('data-label', head[c]||'');
    }
  }
});
})();
