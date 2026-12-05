(function(){
  var f=document.querySelector('.wafloat'); if(!f) return;
  if(document.querySelector('.sticky-bar')){ f.classList.add('wa-hide'); return; }
  var t=document.querySelector('.cta-row');
  if(!t) return;
  function upd(){
    var r=t.getBoundingClientRect();
    var vis=r.bottom>0 && r.top<window.innerHeight;
    f.classList.toggle('wa-hide',vis);
  }
  addEventListener('scroll',upd,{passive:true});
  addEventListener('resize',upd);
  upd();
})();
