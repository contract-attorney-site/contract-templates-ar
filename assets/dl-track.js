/* dl-track.js — تتبّع التحميل + شريط تحميل ثابت على الموبايل + تحميل تلقائي في الكتالوج
   لا يحتاج أي تعديل على الصفحات: يقرأ روابط /files/ الموجودة في الصفحة نفسها. */
(function () {
  var NS = 'arabiccontracts';
  function slugOf(href) { var m = /\/files\/([a-z0-9-]+)\.(docx|pdf)/i.exec(href || ''); return m ? m[1] + '-' + m[2].toLowerCase() : null; }
  function hit(key) {
    try { fetch('https://abacus.jasoncameron.dev/hit/' + NS + '/' + encodeURIComponent(key), { mode: 'no-cors', keepalive: true, cache: 'no-store' }); } catch (e) {}
  }
  function send(path, title, key) {
    try { if (window.goatcounter && window.goatcounter.count) { window.goatcounter.count({ path: path, title: title, event: true }); } } catch (e) {}
    if (key) { hit(key); }
  }
  document.addEventListener('click', function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest('a') : null; if (!a) return;
    var href = a.getAttribute('href') || '';
    var s = slugOf(href);
    if (s) { send('/dl/' + s, (a.getAttribute('download') || s), 'dl-' + s); return; }
    if (/wa\.me/.test(href)) {
      var pg = location.pathname.replace(/^\/|\.html$/g, '') || 'home';
      send('/wa/' + pg, 'whatsapp', 'wa-' + pg);
    }
  }, true);

  var WA = 'https://wa.me/201094475294';
  var WA_SVG = '<svg viewBox="0 0 32 32" aria-hidden="true" focusable="false"><path d="M16 2.7C8.7 2.7 2.8 8.6 2.8 15.9c0 2.6.8 5 2.1 7L3 29.3l6.6-1.9c1.9 1.2 4.1 1.8 6.4 1.8 7.3 0 13.2-5.9 13.2-13.2S23.3 2.7 16 2.7zm0 24.1c-2.1 0-4.1-.6-5.8-1.7l-.4-.3-3.9 1.1 1.1-3.8-.3-.4c-1.2-1.8-1.9-4-1.9-6.2C4.8 9.9 9.8 4.9 16 4.9s11.2 5 11.2 11.1S22.2 26.8 16 26.8zm6.1-8.2c-.3-.2-2-1-2.3-1.1-.3-.1-.5-.2-.8.2-.2.3-.9 1.1-1.1 1.3-.2.2-.4.2-.7.1-.3-.2-1.4-.5-2.7-1.7-1-.9-1.7-2-1.9-2.3-.2-.3 0-.5.1-.7l.5-.6c.2-.2.2-.3.3-.6.1-.2 0-.4 0-.6-.1-.2-.8-1.9-1.1-2.6-.3-.7-.6-.6-.8-.6h-.7c-.2 0-.6.1-1 .5-.3.3-1.2 1.2-1.2 2.9s1.2 3.4 1.4 3.6c.2.2 2.4 3.7 5.9 5.2.8.4 1.5.6 2 .7.8.3 1.6.2 2.2.1.7-.1 2-.8 2.3-1.6.3-.8.3-1.5.2-1.6-.1-.2-.3-.3-.7-.5z"/></svg>';
  var DL_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 3.5v11.2m0 0l-4.2-4.2M12 14.7l4.2-4.2M4.5 19.5h15"/></svg>';

  /* ===== ١) شريط تحميل ثابت على الموبايل ===== */
  function bar() {
    if (window.innerWidth > 820) return;
    var links = [].slice.call(document.querySelectorAll('a[href*="/files/"]')).filter(function (a) {
      return /\.(docx|pdf|zip)(\?|$)/i.test(a.getAttribute('href') || '');
    });
    if (!links.length) return;                       // صفحة بلا ملف: مفيش شريط خالص

    var docx = links.filter(function (a) { return /\.docx/i.test(a.getAttribute('href')); })[0] || links[0];
    var pdf = links.filter(function (a) { return /\.pdf/i.test(a.getAttribute('href')); })[0];

    var el = document.getElementById('ac-dlbar');
    if (!el) { el = document.createElement('div'); el.id = 'ac-dlbar'; el.setAttribute('role', 'region'); el.setAttribute('aria-label', 'تحميل العقد'); }
    el.innerHTML =
      '<a class="ac-dl-main" href="' + docx.getAttribute('href') + '" download aria-label="تحميل العقد ملف Word">' + DL_SVG +
        '<span>تحميل Word<small>مجانًا · بدون تسجيل</small></span></a>' +
      (pdf ? '<a class="ac-dl-alt" href="' + pdf.getAttribute('href') + '" download aria-label="تحميل العقد PDF">PDF</a>' : '') +
      '<a class="ac-dl-wa" href="' + WA + '" aria-label="تواصل واتساب" rel="noopener">' + WA_SVG + '</a>';
    document.body.appendChild(el);

    var st = document.getElementById('ac-dlbar-css');
    if (!st) {
      st = document.createElement('style'); st.id = 'ac-dlbar-css';
      st.textContent = [
        '@media (max-width:820px){',
        '.dlsticky{display:none!important}',
        '.wafloat{display:none!important}',
        '#ac-dlbar{position:fixed;right:0;left:0;bottom:0;z-index:9990;display:flex;gap:8px;align-items:center;direction:rtl;',
        'padding:10px 12px calc(10px + env(safe-area-inset-bottom,0px));background:#fff;border-top:1px solid #E4E0D6;',
        'box-shadow:0 -6px 18px rgba(0,0,0,.16);transition:transform .2s ease}',
        '#ac-dlbar.ac-hide{transform:translateY(115%)}',
        '#ac-dlbar .ac-dl-main{flex:1;display:flex;align-items:center;justify-content:center;gap:9px;min-height:52px;border-radius:10px;',
        'background:linear-gradient(135deg,#D8B95C,#C9A94E);color:#12263A;font:800 15.5px/1.1 "IBM Plex Sans Arabic",system-ui,sans-serif;text-decoration:none}',
        '#ac-dlbar .ac-dl-main svg{width:21px;height:21px;fill:none;stroke:#12263A;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round;flex:none}',
        '#ac-dlbar .ac-dl-main span{display:flex;flex-direction:column;align-items:center;line-height:1.15}',
        '#ac-dlbar .ac-dl-main small{font:600 11px/1.2 "IBM Plex Sans Arabic",system-ui,sans-serif;opacity:.75;margin-top:2px}',
        '#ac-dlbar .ac-dl-alt{flex:none;display:flex;align-items:center;justify-content:center;width:56px;min-height:52px;border-radius:10px;',
        'border:1px solid #12263A;color:#12263A;font:800 13px/1 "IBM Plex Sans Arabic",system-ui,sans-serif;text-decoration:none;background:#fff}',
        '#ac-dlbar .ac-dl-wa{flex:none;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;background:#25D366}',
        '#ac-dlbar .ac-dl-wa svg{width:30px;height:30px;fill:#fff}',
        '}',
        '@media (min-width:821px){#ac-dlbar{display:none}}'
      ].join('');
      document.head.appendChild(st);
    }

    /* يفضل فوق شريط الكوكيز بدل ما يغطيه */
    var syncCC = function () {
      var cc = document.querySelector('.ccbar');
      var up = 0;
      if (cc) { var r = cc.getBoundingClientRect(); if (r.height > 0) up = Math.round(window.innerHeight - r.top); }
      el.style.bottom = up > 0 ? up + 'px' : '0px';
    };
    syncCC(); setTimeout(syncCC, 1200);
    document.addEventListener('click', function () { setTimeout(syncCC, 400); }, true);
    try { if ('MutationObserver' in window) new MutationObserver(syncCC).observe(document.body, { childList: true }); } catch (e) {}
    try { var cc0 = document.querySelector('.ccbar'); if (cc0 && 'ResizeObserver' in window) new ResizeObserver(syncCC).observe(cc0); } catch (e) {}

    /* يختفي لما نص أول زرار تحميل حقيقي يبان في الشاشة */
    var firstDl = document.querySelector('.egy-dl a[href*="/files/"]') || document.querySelector('.egy-dl');
    if (firstDl) {
      var raf = 0;
      var syncBar = function () {
        var r = firstDl.getBoundingClientRect();
        var vis = Math.min(r.bottom, window.innerHeight) - Math.max(r.top, 0);
        el.classList.toggle('ac-hide', r.height > 0 && vis >= r.height * 0.5);
      };
      var onScroll = function () { if (raf) return; raf = requestAnimationFrame(function () { raf = 0; syncBar(); }); };
      window.addEventListener('scroll', onScroll, { passive: true });
      window.addEventListener('resize', onScroll, { passive: true });
      syncBar();
    }
  }

  /* ===== ٢) الكتالوج: «شوف المزيد» بيتحمّل لوحده عند التمرير ===== */
  function catalog() {
    var more = document.getElementById('more');
    if (!more || !('IntersectionObserver' in window)) return;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        io.unobserve(more);
        if (!more.hidden) {
          more.click();
          setTimeout(function () { if (!more.hidden) io.observe(more); }, 200);
        }
      });
    }, { rootMargin: '500px 0px' });
    io.observe(more);
  }

  function boot() { try { bar(); } catch (e) {} try { catalog(); } catch (e) {} }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
