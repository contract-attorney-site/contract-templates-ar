(function(){
  try{ if(localStorage.getItem('cc_ok')==='1') return; }catch(e){}
  function build(){
    if(document.querySelector('.ccbar')) return;
    var d=document.createElement('div');
    d.className='ccbar'; d.setAttribute('role','dialog'); d.setAttribute('aria-label','موافقة الكوكيز');
    d.innerHTML='<span>نستخدم الكوكيز لتحسين التجربة وللإعلانات. <a href="/cookies/">تفاصيل الكوكيز</a></span><button type="button">موافق</button>';
    d.querySelector('button').addEventListener('click',function(){
      try{ localStorage.setItem('cc_ok','1'); }catch(e){}
      d.remove();
    });
    document.body.appendChild(d);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',build); else build();
})();
