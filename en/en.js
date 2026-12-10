/* English store UI: copy / print.
   The cookie bar is NOT here any more: /assets/cookie-consent.js owns it on every
   page and builds the sentence in the page language (it has a Details link and a
   close button; this file's old bar had Accept only). One implementation, one place. */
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
})();
