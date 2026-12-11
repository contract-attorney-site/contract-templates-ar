(function(){
  var f=document.querySelector('.wafloat'); if(!f) return;

  /* ١) الحجم: ٤٨ بدل ٥٦ + زرار «أعلى» يتحرك معاه تلقائيًا (بيقرا نفس المتغيّرات) */
  var st=document.createElement('style');
  st.id='wa-float-v2-css';
  st.textContent=':root{--wa-s:48px}.wafloat svg{width:24px;height:24px}'+
    '.wafloat,.totop{transition:opacity .2s ease,transform .2s ease}'+
    '.floats-scrolling .wafloat,.floats-scrolling .totop{opacity:0;pointer-events:none}'+
    '.wafloat.wa-idle{opacity:.45}'+
    /* موبايل بس: طول ما أيقونة الهيدر على الشاشة العائم مخفي */
    '@media(max-width:820px){.wafloat.wa-nohead{opacity:0;pointer-events:none;transform:translateY(10px)}}'+
    /* حلقة بيضاء بتفصل الزر عن أي خلفية غامقة تحته */
    '.wafloat{box-shadow:0 0 0 3px rgba(255,255,255,.92),0 8px 20px rgba(0,0,0,.3)}'+
    '.totop{box-shadow:0 0 0 3px rgba(255,255,255,.92),0 4px 12px rgba(0,0,0,.22)}';
  document.head.appendChild(st);

  /* ٢) يختفي وقت التمرير ويرجع بعد الوقوف (٤٢٠ms) */
  var root=document.documentElement, t=0, idle=0;
  function rest(){
    root.classList.remove('floats-scrolling');
    clearTimeout(idle);
    idle=setTimeout(function(){ if(!f.classList.contains('wa-hide')) f.classList.add('wa-idle'); },4000);
  }
  function wake(){
    root.classList.add('floats-scrolling');
    f.classList.remove('wa-idle');
    clearTimeout(t); clearTimeout(idle);
    t=setTimeout(rest,420);
  }
  addEventListener('scroll',wake,{passive:true});
  addEventListener('touchstart',wake,{passive:true});
  addEventListener('focusin',wake);

  /* ٣) نفس أسباب الإخفاء القديمة (CTA / الفوتر / الشريط الثابت) */
  var hidden=false, reasons={};
  /* ٠) العائم مبيظهرش طول ما فيه أيقونة واتساب في الهيدر على الشاشة:
     أول شاشة عندها وسيلة تواصل، فالعائم تكرار بيغطي نص.
     مراقبة العنصر نفسه (IntersectionObserver) مش رقم بكسل ثابت — فلو الهيدر ثابت
     (sticky) العائم بيفضل مخفي، ولو الهيدر خرج من الشاشة العائم بياخد مكانه. */
  /* مفيش أيقونة في الهيدر؟ مفيش قاعدة خفي — العائم بيشتغل عادي.
     (ماينفعش نراقب الهيدر نفسه: ثابت في الموقع كله فالعائم هيختفي للأبد من غير سبب.) */
  var hd=document.querySelector('header a[href*="wa.me"]');
  if(hd && 'IntersectionObserver' in window){
    new IntersectionObserver(function(es){
      var on=es[0].isIntersecting;
      if(on) f.classList.remove('wa-idle');
      f.classList.toggle('wa-nohead',on);
    },{threshold:0}).observe(hd);
  } else if(hd){
    var headCheck=function(){ var on=hd.getBoundingClientRect().bottom>0; if(on) f.classList.remove('wa-idle'); f.classList.toggle('wa-nohead',on); };
    addEventListener('scroll',headCheck,{passive:true}); addEventListener('resize',headCheck); headCheck();
  }
  function upd(){
    var h=!!(reasons.buy||reasons.foot||reasons.sticky);
    if(h!==hidden){ hidden=h; f.classList.toggle('wa-hide',h); }
  }
  if(document.querySelector('.sticky-bar')) reasons.sticky=true;
  var cta=document.querySelector('.cta-row');
  function buyCheck(){
    if(!cta){return;}
    var r=cta.getBoundingClientRect();
    reasons.buy = (r.bottom>0 && r.top<window.innerHeight);
    upd();
  }
  if(cta){ addEventListener('scroll',buyCheck,{passive:true}); addEventListener('resize',buyCheck); buyCheck(); }
  var ft=document.querySelector('footer');
  if(ft && 'IntersectionObserver' in window){
    new IntersectionObserver(function(es){ reasons.foot=es[0].isIntersecting; upd(); },{rootMargin:'0px 0px -10px 0px'}).observe(ft);
  }
  upd();
  rest();
  /* ٤) مبيغطيش عنوان ولا عنصر تفاعلى: لو صندوق الزر بيتقاطع مع أى h1/h2 ظاهر على الشاشة،
     أو مع أى a/button/[role=button] (زى زرار «استكشف التفاصيل» فى الكارت)، يختفي.
     (قاعدة المالك: العائم مش فوق أى عنوان، ولا فوق أى عنصر المستخدم بيدوس عليه) */
  var heads=[], cov=false, raf=0;
  function collect(){ heads=[].slice.call(document.querySelectorAll('h1,h2,a,button,[role=button]')); }
  var coverTry=0;
  function coverCheck(){
    raf=0;
    var r=f.getBoundingClientRect();
    /* الصندوق ٠×٠ لحظة القياس (لسه مش متصمّم) — إعادة محاولة محدودة بدل الرجوع النهائى،
       عشان ما نرجعش لـdeadlock زى عيب `display:none` القديم. */
    if(!r.width||!r.height){ if(coverTry<3){coverTry++;setTimeout(soon,120);} return; }
    coverTry=0;
    var hit=false;
    for(var i=0;i<heads.length;i++){
      var el=heads[i];
      if(el===f||f.contains(el))continue;
      var b=el.getBoundingClientRect();
      if(b.width&&b.height&&b.bottom>0&&b.top<innerHeight&&b.right>r.left&&b.left<r.right&&b.bottom>r.top&&b.top<r.bottom){hit=true;break;}
    }
    if(hit!==cov){cov=hit;f.classList.toggle('wa-cover',hit);}
  }
  function soon(){ if(!raf) raf=requestAnimationFrame(coverCheck); }
  collect(); soon();
  addEventListener('scroll',soon,{passive:true});
  addEventListener('resize',soon);
  addEventListener('load',function(){ collect(); soon(); });
  setTimeout(function(){ collect(); soon(); },900);

  /* ٥) إعادة القياس لما الـlayout يتغيّر — مش على scroll بس.
     عيب مقيس: قبول/قفل شريط الكوكيز بيشيل الشريط (٤٨px) فالعنوان مبقاش يقطعه،
     بس مفيش scroll event، فـcoverCheck مكانتش بتتنفذ و`.wa-cover` بتفضل على الزر
     عند قمة الصفحة لحد أول تمرير ١px. */
  var rzT=0;
  function relayout(){
    soon();
    if(!rzT) rzT=setTimeout(function(){ rzT=0; collect(); soon(); },100);
  }
  if('ResizeObserver' in window){
    try{ new ResizeObserver(relayout).observe(document.body); }catch(e){}
  }
  /* الشريط بيتشال بـd.remove() من غير event — نراقب الشجرة ونعيد القياس عند اختفائه */
  if('MutationObserver' in window){
    try{
      new MutationObserver(function(ms){
        for(var i=0;i<ms.length;i++){
          var n=ms[i];
          if(n.removedNodes && n.removedNodes.length){
            for(var j=0;j<n.removedNodes.length;j++){
              var x=n.removedNodes[j];
              if(x.nodeType===1 && (x.classList&&x.classList.contains('ccbar')||x.querySelector&&x.querySelector('.ccbar'))){ relayout(); return; }
            }
          }
          if(n.type==='attributes'){ relayout(); return; }
        }
      }).observe(document.body,{childList:true,subtree:true});
    }catch(e){}
  }
  addEventListener('pageshow',relayout);
})();
