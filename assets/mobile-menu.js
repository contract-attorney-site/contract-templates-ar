(function(){
  function init(){
    var hdr=document.querySelector('header');
    if(!hdr) return;
    var nav=hdr.querySelector('nav')||hdr.querySelector('.nav');
    if(!nav||nav.querySelector('a')===null) return;
    if(hdr.querySelector('.menu-btn')) return;
    var btn=document.createElement('button');
    btn.className='menu-btn'; btn.type='button';
    btn.setAttribute('aria-label','القائمة'); btn.setAttribute('aria-expanded','false');
    btn.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>';
    var bar=hdr.querySelector('.bar')||hdr.firstElementChild||hdr;
    bar.appendChild(btn);
    function setH(){document.documentElement.style.setProperty('--hdr-h',hdr.offsetHeight+'px');}
    setH(); window.addEventListener('resize',setH);
    btn.addEventListener('click',function(e){
      e.stopPropagation();
      var open=nav.getAttribute('data-open')==='true';
      nav.setAttribute('data-open',open?'false':'true'); lock(!open);
      btn.setAttribute('aria-expanded',open?'false':'true');
      setH();
    });
    nav.addEventListener('click',function(e){
      if(e.target.tagName==='A'){nav.setAttribute('data-open','false');btn.setAttribute('aria-expanded','false');lock(false);}
    });
    document.addEventListener('click',function(e){
      if(nav.getAttribute('data-open')==='true'&&!nav.contains(e.target)&&e.target!==btn){nav.setAttribute('data-open','false');btn.setAttribute('aria-expanded','false');lock(false);}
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
