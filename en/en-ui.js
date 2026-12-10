/* English UI strings for the parts the shared script fills in at runtime.
   Only the text is replaced; nothing about the Arabic pages changes. */
(function () {
  var MAP = {
    'تحميل العقد ملف Word': 'Download the contract - Word file',
    'تحميل العقد PDF': 'Download the contract - PDF',
    'إغلاق شريط التحميل': 'Close the download bar',
    'كل التصنيفات': 'All categories',
    'تحميل العقد': 'Download the contract',
    'تحميل Word': 'Download Word',
    'مجانًا · بدون تسجيل': 'Free · no registration',
    'تواصل واتساب': 'Contact on WhatsApp',
    'نستخدم الكوكيز لتحسين التجربة وللإعلانات. ': 'We use cookies to improve the experience and for ads. ',
    'موافقة الكوكيز': 'Cookie consent',
    'التفاصيل': 'Details',
    'موافق': 'Accept',
    'إغلاق': 'Close',
    'القائمة': 'Menu',
    'في المفضلة': 'In favourites',
    'المفضلة': 'Favourites',
    'أقل': 'Less',
    'تم النسخ ✓': 'Copied ✓'
  };
  /* الأطول الأول: «إغلاق شريط التحميل» لازم تتترجم قبل «إغلاق»،
     وإلا «إغلاق» بتاخد مكانها وتسيب «شريط التحميل» عربى فى الـaria-label. */
  var KEYS = Object.keys(MAP).sort(function (a, b) { return b.length - a.length; });
  function fix(node) {
    if (!node || !node.nodeValue) return;
    var t = node.nodeValue, out = t;
    for (var i = 0; i < KEYS.length; i++) {
      var k = KEYS[i];
      if (out.indexOf(k) >= 0) out = out.split(k).join(MAP[k]);
    }
    if (out !== t) node.nodeValue = out;
  }
  function attrs(root) {
    if (!root || root.nodeType !== 1) return;
    var els = root.querySelectorAll ? root.querySelectorAll('[aria-label],[title],[placeholder]') : [];
    var all = [root].concat([].slice.call(els));
    all.forEach(function (el) {
      ['aria-label', 'title', 'placeholder'].forEach(function (a) {
        var v = el.getAttribute && el.getAttribute(a);
        if (!v) return;
        var o = v;
        for (var i = 0; i < KEYS.length; i++) {
          var k = KEYS[i];
          if (o.indexOf(k) >= 0) o = o.split(k).join(MAP[k]);
        }
        if (o !== v) el.setAttribute(a, o);
      });
    });
  }
  function walk(root) {
    if (!root) return;
    if (root.nodeType === 3) { fix(root); return; }
    if (root.nodeType !== 1 && root.nodeType !== 9) return;
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    var n, list = [];
    while ((n = w.nextNode())) list.push(n);
    list.forEach(fix);
    attrs(root.nodeType === 1 ? root : document.body);
  }
  function start() {
    walk(document.body);
    try {
      new MutationObserver(function (ms) {
        ms.forEach(function (m) {
          if (m.type === 'characterData') fix(m.target);
          else Array.prototype.forEach.call(m.addedNodes || [], walk);
        });
      }).observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true });
    } catch (e) {}
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
