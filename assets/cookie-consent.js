(function(){
  try{ if(localStorage.getItem('cc_ok')==='1') return; }catch(e){}
  var CSS='.ccbar{position:fixed;left:0;right:0;bottom:0;z-index:99999;display:flex;gap:12px;align-items:center;justify-content:center;flex-wrap:wrap;background:#0a234c;color:#fff;font:15px/1.75 system-ui,"Segoe UI",Tahoma,sans-serif;padding:14px 16px calc(16px + env(safe-area-inset-bottom));box-shadow:0 -6px 24px rgba(10,35,76,.3);direction:rtl;text-align:center}.ccbar span{max-width:60ch}.ccbar a{color:#e8c66a;text-decoration:underline}.ccbar button{background:#d8b04a;color:#0a234c;border:0;border-radius:9px;padding:10px 26px;font:inherit;font-weight:700;cursor:pointer}.ccbar button:focus-visible{outline:3px solid #fff;outline-offset:2px}';
  function build(){
    if(document.querySelector('.ccbar')) return;
    var st=document.createElement('style'); st.textContent=CSS; document.head.appendChild(st);
    var d=document.createElement('div');
    d.className='ccbar'; d.setAttribute('role','dialog'); d.setAttribute('aria-label','موافقة الكوكيز');
    d.innerHTML='<span>نستخدم الكوكيز لتحسين التجربة وللإعلانات. <a href="/cookies/">تفاصيل الكوكيز</a></span><button type="button">موافق</button>';
    d.querySelector('button').addEventListener('click',function(){
      try{ localStorage.setItem('cc_ok','1'); }catch(e){}
      d.remove();
    });
    document.body.appendChild(d);
    var sb=document.querySelector('.dlsticky');
    if(sb){ var bh=sb.getBoundingClientRect().height; if(bh>0) d.style.bottom=Math.round(bh+10)+'px'; }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',build); else build();
})();
