(function(){
  function slugOf(href){var m=/\/files\/([a-z0-9-]+)\.docx/.exec(href||'');return m?m[1]:null;}
  function send(path,title){
    try{ if(window.goatcounter&&window.goatcounter.count){window.goatcounter.count({path:path,title:title,event:true});} }catch(e){}
    try{ (window.__dl=window.__dl||[]).push(path); }catch(e){}
  }
  document.addEventListener('click',function(ev){
    var a=ev.target&&ev.target.closest?ev.target.closest('a'):null; if(!a)return;
    var href=a.getAttribute('href')||'';
    var s=slugOf(href);
    if(s){ send('/dl/'+s,(a.getAttribute('download')||s)); return; }
    if(/wa\.me/.test(href)){ send('/wa/'+(location.pathname.replace(/^\/|\.html$/g,'')||'home'),'whatsapp'); }
  },true);
})();
