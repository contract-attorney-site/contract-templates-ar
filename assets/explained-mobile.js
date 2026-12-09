(function(){
  var mobile = window.matchMedia && matchMedia('(max-width:820px)').matches;
  if(!mobile) return;

  /* ===== ١) شريط «افتح النموذج» الثابت ===== */
  var cta=document.querySelector('.cl-aside a.cl-cta, .cl-aside .cl-cta');
  if(cta && !document.querySelector('.exp-cta-bar')){
    var st=document.createElement('style');
    st.textContent=
      '.exp-cta-bar{position:fixed;left:0;right:0;bottom:0;z-index:60;display:flex;align-items:center;justify-content:center;padding:10px 14px calc(10px + env(safe-area-inset-bottom));background:#12263A;text-decoration:none;box-shadow:0 -6px 18px rgba(0,0,0,.22);transform:translateY(0);transition:transform .2s ease}'+
      '.exp-cta-bar .b{background:#B08D57;color:#12263A;border-radius:10px;padding:11px 20px;font:700 16px/1.2 inherit;display:inline-block}'+
      '.exp-cta-bar--off{transform:translateY(120%)}'+
      '.exp-toc{margin:0 0 18px;border:1px solid #e5e0d6;background:#fff;border-radius:12px;overflow:hidden}'+
      '.exp-toc-b{display:flex;width:100%;align-items:center;justify-content:space-between;gap:10px;padding:12px 14px;background:none;border:0;font:700 15px/1.2 inherit;color:#12263A;cursor:pointer}'+
      '.exp-toc-b i{font-style:normal;color:#B08D57;transition:transform .2s ease}'+
      '.exp-toc-b[aria-expanded="true"] i{transform:rotate(180deg)}'+
      '.exp-toc-l{list-style:none;margin:0;padding:0 14px 12px;display:grid;gap:2px}'+
      '.exp-toc-l a{display:block;padding:8px 0;color:#1c2534;text-decoration:none;font-size:14.5px;border-top:1px solid #f0ece3}'+
      '.exp-toc-l a:first-child{border-top:0}'+
      '.exp-toc-l[hidden]{display:none!important}';
    document.head.appendChild(st);

    var a=document.createElement('a');
    a.className='exp-cta-bar'; a.href=cta.getAttribute('href')||'#';
    a.innerHTML='<span class="b">'+cta.textContent.trim()+' ←</span>';
    document.body.appendChild(a);
    var barH=a.getBoundingClientRect().height||69;
    document.body.style.paddingBottom=(barH+10)+'px';
    document.documentElement.style.setProperty('--wa-b',(barH+14)+'px');

    /* يختفي بمجرد ما الزر الأصلي يبان ولو جزئيًا: threshold 0 */
    if('IntersectionObserver' in window){
      new IntersectionObserver(function(es){
        a.classList.toggle('exp-cta-bar--off', es[0].isIntersecting);
      },{threshold:0,rootMargin:'0px'}).observe(cta);
    }
  }

  /* ===== ٢) «في هذه الصفحة» كسطر بيتفتح تحت العنوان ===== */
  var h3=[].slice.call(document.querySelectorAll('.cl-aside h3')).filter(function(h){return /في هذه الصفحة/.test(h.textContent||'');})[0];
  var list=h3?h3.nextElementSibling:null;
  if(list && /^(UL|OL)$/.test(list.tagName) && !document.querySelector('.exp-toc')){
    var links=[].slice.call(list.querySelectorAll('a[href^="#"]'));
    if(links.length>2){
      var box=document.createElement('div');
      box.className='exp-toc';
      var btn=document.createElement('button');
      btn.type='button'; btn.className='exp-toc-b'; btn.setAttribute('aria-expanded','false');
      btn.innerHTML='<span>في هذه الصفحة</span><i>▾</i>';
      var ul=document.createElement('ul'); ul.className='exp-toc-l'; ul.hidden=true;
      links.forEach(function(L){
        var li=document.createElement('li');
        var c=document.createElement('a');
        c.href=L.getAttribute('href'); c.textContent=(L.textContent||'').trim();
        li.appendChild(c); ul.appendChild(li);
      });
      box.appendChild(btn); box.appendChild(ul);
      var main=document.querySelector('main')||document.body;
      main.insertBefore(box, main.firstChild);
      btn.addEventListener('click',function(){
        var open=btn.getAttribute('aria-expanded')==='true';
        btn.setAttribute('aria-expanded',open?'false':'true');
        ul.hidden=open;
      });
      ul.addEventListener('click',function(e){
        if(e.target.tagName==='A'){ btn.setAttribute('aria-expanded','false'); ul.hidden=true; }
      });
      /* الفهرس المدفون في آخر الصفحة يتشال على الموبايل — بقى فوق */
      h3.style.display='none'; list.style.display='none';
    }
  }
})();
