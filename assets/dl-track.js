(function(){
  var NS='arabiccontracts';
  function slugOf(href){var m=/\/files\/([a-z0-9-]+)\.docx/.exec(href||'');return m?m[1]:null;}
  function hit(key){
    try{ fetch('https://abacus.jasoncameron.dev/hit/'+NS+'/'+encodeURIComponent(key),{mode:'no-cors',keepalive:true,cache:'no-store'}); }catch(e){}
  }
  function send(path,title,key){
    try{ if(window.goatcounter&&window.goatcounter.count){window.goatcounter.count({path:path,title:title,event:true});} }catch(e){}
    if(key){ hit(key); }
  }
  document.addEventListener('click',function(ev){
    var a=ev.target&&ev.target.closest?ev.target.closest('a'):null; if(!a)return;
    var href=a.getAttribute('href')||'';
    var s=slugOf(href);
    if(s){ send('/dl/'+s,(a.getAttribute('download')||s),'dl-'+s); return; }
    if(/wa\.me/.test(href)){ send('/wa/'+(location.pathname.replace(/^\/|\.html$/g,'')||'home'),'whatsapp','wa-'+(location.pathname.replace(/^\/|\.html$/g,'')||'home')); }
  },true);
})();
