(function(){
  var f=document.querySelector('.wafloat'); if(!f) return;
  var hidden=false, reasons={};
  function upd(){
    var h=!!(reasons.buy||reasons.foot||reasons.sticky);
    if(h!==hidden){ hidden=h; f.classList.toggle('wa-hide',h); }
  }
  if(document.querySelector('.sticky-bar')) reasons.sticky=true;
  var t=document.querySelector('.cta-row');
  function buyCheck(){
    if(!t){return;}
    var r=t.getBoundingClientRect();
    reasons.buy = (r.bottom>0 && r.top<window.innerHeight);
    upd();
  }
  if(t){ addEventListener('scroll',buyCheck,{passive:true}); addEventListener('resize',buyCheck); buyCheck(); }
  var ft=document.querySelector('footer');
  if(ft && 'IntersectionObserver' in window){
    new IntersectionObserver(function(es){ reasons.foot=es[0].isIntersecting; upd(); },{rootMargin:'0px 0px -10px 0px'}).observe(ft);
  }
  upd();
})();
