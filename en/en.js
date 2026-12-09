/* English store UI: copy / print, and the cookie notice in English.
   Kept separate from the Arabic UI script so neither store shows the other's copy. */
(function () {
  document.addEventListener('click', function (e) {
    var cp = e.target.closest && e.target.closest('[data-copy-text]');
    if (cp) {
      var src = document.getElementById('contract-fulltext') || document.querySelector('main');
      var txt = src ? src.innerText.replace(/\n{3,}/g, '\n\n') : '';
      var done = function () {
        var o = cp.textContent;
        cp.textContent = 'Copied \u2713';
        setTimeout(function () { cp.textContent = o; }, 1600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt).then(done, function () {});
      } else {
        var ta = document.createElement('textarea');
        ta.value = txt; document.body.appendChild(ta); ta.select();
        try { document.execCommand('copy'); done(); } catch (err) {}
        document.body.removeChild(ta);
      }
      return;
    }
    var pr = e.target.closest && e.target.closest('[data-print]');
    if (pr) { e.preventDefault(); window.print(); }
  });

  try { if (localStorage.getItem('cc_ok') === '1') return; } catch (e) { return; }
  var css = '.ccbar{position:fixed;left:0;right:0;bottom:0;z-index:99999;display:flex;flex-wrap:nowrap;gap:8px;align-items:center;background:#0a234c;color:#fff;font:13.5px/1.5 Inter,system-ui,sans-serif;padding:8px 12px calc(8px + env(safe-area-inset-bottom));box-shadow:0 -4px 14px rgba(10,35,76,.25);direction:ltr}'
    + '.ccbar .cct{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}'
    + '.ccbar a{color:#e8c66a;text-decoration:underline}'
    + '.ccbar .ccb{flex:0 0 auto;background:#d8b04a;color:#0a234c;border:0;border-radius:8px;padding:6px 16px;font:inherit;font-weight:700;cursor:pointer}'
    + '@media(max-width:520px){.ccbar{font-size:12.5px}.ccbar .cct{white-space:normal}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  var bar = document.createElement('div');
  bar.className = 'ccbar'; bar.setAttribute('role', 'region'); bar.setAttribute('aria-label', 'Cookies');
  bar.innerHTML = '<span class="cct">This site uses cookies to measure visits and improve the pages. Read the <a href="/en/cookies/">cookie notice</a>.</span>'
    + '<button type="button" class="ccb">Accept</button>';
  bar.querySelector('.ccb').addEventListener('click', function () {
    try { localStorage.setItem('cc_ok', '1'); } catch (e) {}
    bar.remove(); if(ro){try{ro.disconnect();}catch(e){}ro=null;} document.body.style.paddingBottom='';
  });
  document.body.appendChild(bar);
  var ro=null;
  function pad(){var h=Math.round(bar.getBoundingClientRect().height);if(h>0)document.body.style.setProperty('padding-bottom',h+'px','important');else document.body.style.removeProperty('padding-bottom');}
  requestAnimationFrame(pad);
  if(window.ResizeObserver){try{ro=new ResizeObserver(pad);ro.observe(bar);}catch(e){ro=null;window.addEventListener('resize',pad);}}
  else{window.addEventListener('resize',pad);}

})();
