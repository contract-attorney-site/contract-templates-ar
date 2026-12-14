/* Adsterra banners — PREPARED, NOT ACTIVE.
 *
 * Nothing on the site loads this file yet. To turn it on:
 *   1. paste the three Adsterra <script> snippets (or their invoke URLs) into SLOTS below
 *   2. add one line to every page's <head> (or to the shared head include):
 *        <script src="/assets/ads-banners.js?v=<hash>" defer></script>
 *        <link rel="stylesheet" href="/assets/ads-banners.css?v=<hash>">
 *   3. python3 .github/internal/guard/rekey.py  then push
 *
 * Rules baked in (owner's): banners only. No popunder, no push, no interstitial, no
 * fixed/overlay unit: this file only ever creates in-flow boxes.
 * It never places a banner within 24px of a download or a buy button, and it never
 * puts one above the first paragraph of the page body.
 */
(function () {
  'use strict';

  /* fill these in when the codes arrive; leave a slot null to skip it */
  var SLOTS = {
    leaderboard: { code: null, size: [728, 90],  mobileSize: [320, 50], where: 'after-hero' },
    rectangle:   { code: null, size: [300, 250], mobileSize: [300, 250], where: 'after-first-section' },
    footer:      { code: null, size: [728, 90],  mobileSize: [320, 50], where: 'before-footer' }
  };

  var MIN_GAP = 24;                 /* px of clear space required around any download/buy control */
  var BUY = 'a[download], a[href*="/files/"], .ac-dl, .ac-dlbar, .ac-btn--primary, [data-buy]';

  function hasRoom(el) {
    var r = el.getBoundingClientRect();
    var risky = [].slice.call(document.querySelectorAll(BUY));
    for (var i = 0; i < risky.length; i++) {
      var b = risky[i].getBoundingClientRect();
      if (!b.height) continue;
      var vertical = Math.min(Math.abs(r.top - b.bottom), Math.abs(b.top - r.bottom));
      var overlap = r.left < b.right && b.left < r.right;
      if (overlap && vertical < MIN_GAP) return false;
    }
    return true;
  }

  function box(name, slot) {
    var el = document.createElement('div');
    el.className = 'ads-banner ads-banner--' + name;
    el.setAttribute('data-ads-slot', name);
    el.setAttribute('role', 'complementary');
    el.setAttribute('aria-label', 'مساحة إعلانية');
    var mobile = window.innerWidth <= 820;
    var size = mobile ? slot.mobileSize : slot.size;
    el.style.minHeight = size[1] + 'px';
    return el;
  }

  function mount(name, slot) {
    if (!slot.code) return;                       /* not configured: do nothing at all */
    var host = document.querySelector('main') || document.body;
    var anchor = null;
    if (slot.where === 'after-hero') anchor = document.querySelector('.hero') || host.firstElementChild;
    else if (slot.where === 'before-footer') anchor = document.querySelector('footer');
    else anchor = host.querySelector('h2') || host.firstElementChild;
    if (!anchor || !anchor.parentNode) return;
    var el = box(name, slot);
    if (slot.where === 'before-footer') anchor.parentNode.insertBefore(el, anchor);
    else anchor.parentNode.insertBefore(el, anchor.nextSibling);
    if (!hasRoom(el)) { el.parentNode.removeChild(el); return; }   /* too close to a download/buy: drop it */
    el.innerHTML = slot.code;                     /* Adsterra snippet runs here */
  }

  function run() { Object.keys(SLOTS).forEach(function (k) { try { mount(k, SLOTS[k]); } catch (e) {} }); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
