/* Adsterra banner units — the only place the ad code lives.
 *
 * Any page that carries these two tags gets all three units automatically:
 *   <link rel="stylesheet" href="/assets/ads-units.css?v=<hash>">
 *   <script src="/assets/ads-units.js?v=<hash>" defer></script>
 *
 * Placement (owner's rules): never above the header, never within 24px of a
 * download or buy control, one unit visible per screen width.
 *   728x90  -> immediately before <footer>
 *   300x250 -> 26px below the first action bar / download block
 *   320x50  -> before </body>
 * Changing the ad code later = editing this file only.
 */
(function () {
  'use strict';
  var K = {
    mid:    { key: '305d789d46382ab3a92ec44cad3b49c7', w: 300, h: 250 },  /* 300x250 */
    top:    { key: 'c99a212313848e0f01f04359f3098c60', w: 728, h: 90 },   /* 728x90  */
    footer: { key: 'cfa94c2efe5d62d17c16b58a83c382a6', w: 320, h: 50 }    /* 320x50  */
  };

  function unit(name) {
    var el = document.createElement('div');
    el.className = 'adz adz-' + name;
    var s = document.createElement('script');
    s.text = "atOptions = {'key':'" + K[name].key + "','format':'iframe','height':" + K[name].h +
             ",'width':" + K[name].w + ",'params':{}};";
    var t = document.createElement('script');
    t.setAttribute('data-cfasync', 'false');
    t.src = 'https://bauval.org/22/' + K[name].key;
    el.appendChild(s);
    el.appendChild(t);
    return el;
  }

  function nearBuy(el) {
    var r = el.getBoundingClientRect();
    var buy = document.querySelectorAll('a[download], a[href*="/files/"], .ac-dl, .ac-dlbar, .ac-btn--primary');
    for (var i = 0; i < buy.length; i++) {
      var b = buy[i].getBoundingClientRect();
      if (!b.height) continue;
      var gap = Math.min(Math.abs(r.top - b.bottom), Math.abs(b.top - r.bottom));
      if (r.left < b.right && b.left < r.right && gap < 24) return true;
    }
    return false;
  }

  function run() {
    var body = document.body;
    if (!body) return;
    /* 320x50 before </body> */
    body.appendChild(unit('footer'));
    /* 728x90 immediately before the footer */
    var f = document.querySelector('footer');
    if (f && f.parentNode) f.parentNode.insertBefore(unit('top'), f);
    /* 300x250 below the action bar, with clear space */
    var a = document.querySelector('.ac-actions, .ac-actions--v2, .ac-dl, .lt-tools');
    if (a && a.parentNode) {
      var holder = document.createElement('div');
      holder.style.margin = '26px auto';
      holder.appendChild(unit('mid'));
      a.parentNode.insertBefore(holder, a.nextSibling);
      if (nearBuy(holder)) holder.parentNode.removeChild(holder);   /* too close: drop it */
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
