/* namadhij.js — بحث داخل التصنيف + عدّاد + ربط التصنيفات. ما بيغيّرش أى لينك. */
(function(){
  'use strict';
  var main=document.querySelector('main'); if(!main) return;
  var lists=[].slice.call(main.querySelectorAll('ul')).filter(function(ul){
    var as=ul.querySelectorAll(':scope > li > a');
    return as.length>=3 && as.length===ul.querySelectorAll(':scope > li').length;
  });
  if(!lists.length) return;
  var items=[]; lists.forEach(function(ul){ ul.classList.add('nm-list');
    [].slice.call(ul.children).forEach(function(li){ items.push(li); }); });
  var fromItemList=false;
  var total=(function(){
    var ls=document.querySelectorAll('script[type="application/ld+json"]');
    for(var i=0;i<ls.length;i++){ try{ var d=JSON.parse(ls[i].textContent);
      if(d && d.mainEntity && d.mainEntity['@type']==='ItemList' && d.mainEntity.numberOfItems>0){ fromItemList=true; return d.mainEntity.numberOfItems; }
    }catch(e){} }
    return items.length;
  })();
  // صفحة الأب: مفيش ItemList → مفيش عدّاد ولا بحث ولا شرائح تصنيفات
  if(!fromItemList) return;

  // العدّاد: بيتحط فى HTML من الأول (مفيش إزاحة)، والـJS بيحطه بس لو مش موجود
  var h1=main.querySelector('h1');
  if(h1 && total && fromItemList && !h1.querySelector('.nm-count')){
    var b=document.createElement('span'); b.className='nm-count'; b.textContent=total+' نموذجًا';
    h1.appendChild(document.createTextNode(' ')); h1.appendChild(b);
  }

  // مربع البحث
  var wrap=document.createElement('div'); wrap.className='nm-search';
  wrap.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>'+
    '<input type="search" id="nmQ" placeholder="ابحث داخل '+total+' نموذجًا…" aria-label="ابحث داخل التصنيف">';
  var status=document.createElement('p'); status.className='nm-status';
  var firstList=lists[0];
  firstList.parentNode.insertBefore(wrap, firstList);
  firstList.parentNode.insertBefore(status, firstList);

  var q=wrap.querySelector('#nmQ'), timer=null;
  function norm(s){ return (s||'').replace(/[\u064B-\u0652]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').trim(); }
  function run(){
    var term=norm(q.value); var n=0;
    items.forEach(function(li){
      var hit=!term || norm(li.textContent).indexOf(term)>-1;
      li.classList.toggle('nm-hide', !hit); if(hit) n++;
    });
    // إخفاء الأقسام الفاضية
    lists.forEach(function(ul){
      var shown=[].slice.call(ul.children).filter(function(li){ return !li.classList.contains('nm-hide'); }).length;
      var prev=ul.previousElementSibling;
      if(prev && /^H2$/i.test(prev.tagName)) prev.style.display = shown ? '' : 'none';
      ul.style.display = shown ? '' : 'none';
    });
    status.innerHTML = term ? ('<b>'+n+'</b> نتيجة من '+total) : '';
  }
  q.addEventListener('input', function(){ clearTimeout(timer); timer=setTimeout(run,120); });

  // ربط التصنيفات التانية
  var cats=[['rental','عقود الإيجار'],['employment','عقود العمل'],['sale-gifts','بيع وهبات'],['powers-of-attorney','توثيق ووكالات وإقرارات'],
    ['partnership','عقود الشراكة'],['contracting','عقود المقاولات'],['services-consulting','خدمات واستشارات'],
    ['wages-leave','أجور وإجازات وجزاءات'],['resignation','خطاب استقالة'],['employee-file','ملف الموظف ولوائحه'],
    ['requests-certificates','طلبات ومعاينات وإفادات'],['custody-notices','عهد وإخطارات وتسويات'],['mortgage-guarantee','رهن وضمان وتمويل'],
    ['insurance-travel-training','تأمين وسفر وتدريب'],['admin-minutes-tech','إدارة ومحاضر وتقنية'],['wills-estates','وصايا وتركات'],
    ['companies-trade','شركات وتجارة']];
  var here=location.pathname.replace(/\/$/,'').split('/').pop().replace(/\.html$/,'');
  var box=document.createElement('section'); box.className='nm-cats';
  var html='<h2>تصنيفات تانية</h2><ul>';
  cats.forEach(function(c){ if(c[0]===here) return; html+='<li><a href="/namadhij/'+c[0]+'/">'+c[1]+'</a></li>'; });
  html+='<li><a href="/namadhij/">كل التصنيفات</a></li></ul>';
  box.innerHTML=html; main.appendChild(box);
})();
