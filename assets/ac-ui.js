(function(){
var K='ac_favs_v1';
function read(){try{return JSON.parse(localStorage.getItem(K)||'[]')}catch(e){return[]}}
function write(a){try{localStorage.setItem(K,JSON.stringify(a))}catch(e){}}
function sync(){
  var f=read();
  document.querySelectorAll('[data-fav]').forEach(function(b){
    var on=f.indexOf(b.getAttribute('data-fav'))>-1;
    b.classList.toggle('is-on',on);
    b.setAttribute('aria-pressed',on?'true':'false');
    var t=b.querySelector('.fav-txt'); if(t) t.textContent=on?'في المفضلة':'المفضلة';
    var ic=b.querySelector('.fav-ic'); if(ic) ic.textContent=on?'\u2665':'\u2661';
  });
  document.querySelectorAll('.fav-count').forEach(function(c){c.textContent=f.length;c.hidden=!f.length;});
  document.dispatchEvent(new CustomEvent('ac:favs',{detail:f}));
}
function toggle(slug){var f=read(),i=f.indexOf(slug);if(i>-1)f.splice(i,1);else f.push(slug);write(f);sync();}
document.addEventListener('click',function(e){
  var fav=e.target.closest('[data-fav]');
  if(fav){e.preventDefault();toggle(fav.getAttribute('data-fav'));return;}
  var cp=e.target.closest('[data-copy-text]');
  if(cp){
    var src=document.getElementById('contract-fulltext')||document.querySelector('main');
    var txt=src?src.innerText.replace(/\n{3,}/g,'\n\n'):'';
    var done=function(){var o=cp.textContent;cp.textContent='تم النسخ ✓';setTimeout(function(){cp.textContent=o;},1600);};
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(done,function(){});}
    else{var ta=document.createElement('textarea');ta.value=txt;document.body.appendChild(ta);ta.select();try{document.execCommand('copy');done();}catch(err){}document.body.removeChild(ta);}
    return;
  }
  var pr=e.target.closest('[data-print]');
  if(pr){e.preventDefault();window.print();return;}
});
window.ACFav={list:read,remove:function(s){write(read().filter(function(x){return x!==s}));sync();},toggle:toggle,sync:sync};
if(document.readyState!=='loading')sync();else document.addEventListener('DOMContentLoaded',sync);
})();
