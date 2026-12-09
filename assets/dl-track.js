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

    /* يختفي وهو أي زر تحميل جوّه الصفحة ظاهر، ويرجع أول ما يخرج منها */
    var cands = [], heroFound = false;
    var collect = function () {
      if (!cands.length) {
        var row = document.querySelector('.egy-dl a[href*="/files/"]') || document.querySelector('.egy-dl');
        if (row) cands.push(row);
      }
      if (!heroFound) {
        var hero = document.getElementById('ac-herocta');
        if (hero) { cands.push(hero); heroFound = true; }
      }
    };
    var raf = 0;
    var syncBar = function () {
      collect();
      if (!cands.length) return;
      var on = false;
      for (var i = 0; i < cands.length; i++) {
        var r = cands[i].getBoundingClientRect();
        var vis = Math.min(r.bottom, window.innerHeight) - Math.max(r.top, 0);
        if (r.height > 0 && vis >= r.height * 0.5) { on = true; break; }
      }
      el.classList.toggle('ac-hide', on);
    };
    var onScroll = function () { if (raf) return; raf = requestAnimationFrame(function () { raf = 0; syncBar(); }); };
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll, { passive: true });
    window.addEventListener('load', syncBar);
    syncBar();
    setTimeout(syncBar, 400);
    setTimeout(syncBar, 1500);
  }

  /* ===== ١.٥) صفحة العقد: زرار تحميل ذهبي في الهيرو + صف أيقونات ===== */
  var ICO = {
    copy: { k: 'copy', h: '<svg data-ico="copy" viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg>' },
    wa: { k: 'wa', h: '<svg data-ico="wa" viewBox="0 0 32 32" aria-hidden="true" style="fill:currentColor;stroke:none"><path d="M16 2.7C8.7 2.7 2.8 8.6 2.8 15.9c0 2.6.8 5 2.1 7L3 29.3l6.6-1.9c1.9 1.2 4.1 1.8 6.4 1.8 7.3 0 13.2-5.9 13.2-13.2S23.3 2.7 16 2.7zm6.1 16.1c-.3.7-1.6 1.4-2.3 1.6-.6.1-1.4.2-2.2-.1-.5-.1-1.2-.3-2-.7-3.5-1.5-5.7-5-5.9-5.2-.2-.2-1.4-1.9-1.4-3.6s.9-2.6 1.2-2.9c.3-.4.7-.5 1-.5h.7c.2 0 .5-.1.8.6.3.7 1 2.4 1.1 2.6.1.2.2.4 0 .6-.1.2-.1.3-.3.6l-.5.6c-.1.2-.3.4-.1.7.2.3.9 1.4 1.9 2.3 1.3 1.2 2.4 1.5 2.7 1.7.3.1.5.1.7-.1.2-.2.9-1 1.1-1.3.3-.4.5-.3.8-.2.3.1 2 .9 2.3 1.1.3.2.5.2.6.3.1.1.1.8-.2 1.5z"/></svg>' },
    print: { k: 'print', h: '<svg data-ico="print" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 9V4h10v5"/><rect x="4" y="9" width="16" height="7" rx="2"/><path d="M7 14h10v6H7z"/></svg>' },
    back: { k: 'back', h: '<svg data-ico="back" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6l6 6-6 6"/><path d="M4 4v16"/></svg>' },
    fav: { k: 'fav', h: '<svg data-ico="fav" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-7-9.3A4 4 0 0 1 12 7a4 4 0 0 1 7 3.7C19 15.6 12 20 12 20z"/></svg>' },
    check: { k: 'check', h: '<svg data-ico="check" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.6l4.6 4.6L19 7.6"/></svg>' }
  };
  function pickIco(t) {
    t = (t || '').trim();
    if (/انسخ|نسخ/.test(t)) return ICO.copy;
    if (/واتساب/.test(t)) return ICO.wa;
    if (/اطبع|طباعة/.test(t)) return ICO.print;
    if (/رجوع|القائمة/.test(t)) return ICO.back;
    if (/المفضلة|مفضل/.test(t)) return ICO.fav;
    return null;
  }
  /* النص بيفضل في الـDOM زي ما هو — الأيقونة بس بتتضاف قبله، والإخفاء بيحصل بـCSS على الموبايل */
  function wantIco(el) {
    var lbl = (el.textContent || '').replace(/\u2661/g, '').replace(/\s+/g, ' ').trim();
    if (/تم النسخ/.test(lbl)) return ICO.check;
    return pickIco(lbl) || pickIco(el.getAttribute('aria-label') || '');
  }
  function syncIcon(el) {
    var want = wantIco(el);
    if (!want) return;
    var cur = el.querySelector('svg[data-ico]');
    if (!cur) el.insertAdjacentHTML('afterbegin', want.h);
    else if (cur.getAttribute('data-ico') !== want.k) cur.outerHTML = want.h;
  }
  function contractHero() {
    var actions = document.querySelector('.ac-actions');
    var links = [].slice.call(document.querySelectorAll('a[href*="/files/"]')).filter(function (a) {
      return /\.(docx|pdf|zip)(\?|$)/i.test(a.getAttribute('href') || '');
    });
    var docx = links.filter(function (a) { return /\.docx/i.test(a.getAttribute('href')); })[0] || links[0];
    var host = document.querySelector('.hero') || document.querySelector('main');
    if (!host) return;

    if (docx && !document.getElementById('ac-herocta')) {
      var cta = document.createElement('a');
      cta.id = 'ac-herocta';
      cta.href = docx.getAttribute('href');
      cta.setAttribute('download', '');
      cta.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5v11.2m0 0l-4.2-4.2M12 14.7l4.2-4.2M4.5 19.5h15"/></svg>'
        + '<span>تحميل Word<small>مجانًا · بدون تسجيل</small></span>';
      var h1 = host.querySelector('h1');
      var after = h1 || actions;
      if (after && after.parentNode) after.parentNode.insertBefore(cta, after.nextSibling);
      else host.insertBefore(cta, host.firstChild);
    }

    if (actions && !actions.getAttribute('data-ac-icons')) {
      actions.setAttribute('data-ac-icons', '1');
      [].slice.call(actions.children).forEach(function (el) {
        var lbl = (el.textContent || '').replace(/\u2661/g, '').replace(/\s+/g, ' ').trim();
        if (lbl && !el.getAttribute('aria-label')) el.setAttribute('aria-label', lbl);
        if (lbl && !el.getAttribute('title')) el.setAttribute('title', lbl);
        syncIcon(el);
      });
      /* «تم النسخ ✓» بيستبدل نص الزرار — نبدّل الأيقونة لعلامة صح ونرجّعها بعده */
      /* النص بيفضل في الـDOM — بنخفي الحروف على الموبايل بـfont-size:0 inline لأن style.css
         فيها قفل تايبوغرافي بـ!important على عناصر الأزرار، وأي قاعدة عادية بتخسر معاه */
      var mq820 = window.matchMedia('(max-width:820px)');
      var applyFs = function () {
        [].slice.call(actions.children).forEach(function (el) {
          if (mq820.matches) el.style.setProperty('font-size', '0', 'important');
          else el.style.removeProperty('font-size');
        });
      };
      applyFs();
      if (mq820.addEventListener) mq820.addEventListener('change', applyFs);
      else if (mq820.addListener) mq820.addListener(applyFs);
      if ('MutationObserver' in window) {
        var pend = null;
        new MutationObserver(function () {
          if (pend) return;
          pend = setTimeout(function () {
            pend = null;
            [].slice.call(actions.children).forEach(syncIcon);
          }, 0);
        }).observe(actions, { childList: true, subtree: true, characterData: true });
      }
    }

    if (!document.getElementById('ac-herocta-css')) {
      var st = document.createElement('style');
      st.id = 'ac-herocta-css';
      st.textContent = [
        '#ac-herocta{display:flex;align-items:center;justify-content:center;gap:9px;min-height:52px;margin:14px 0 0;padding:10px 18px;',
        'border-radius:12px;background:linear-gradient(135deg,#D8B95C,#C9A94E);color:#12263A;text-decoration:none;',
        'font:800 16px/1.15 "IBM Plex Sans Arabic",system-ui,sans-serif;box-shadow:0 10px 26px -16px rgba(0,0,0,.55)}',
        '#ac-herocta svg{width:21px;height:21px;fill:none;stroke:#12263A;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round;flex:none}',
        '#ac-herocta span{display:flex;flex-direction:column;align-items:center;line-height:1.15}',
        '#ac-herocta small{font-weight:600;font-size:11.5px;opacity:.75;margin-top:2px}',
        '@media (min-width:821px){#ac-herocta{display:inline-flex;min-height:50px;padding:0 26px;margin:16px 0 0}}',
        '.ac-actions .ac-btn svg{flex:none;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}',
        '.ac-actions .fav-ic{display:none!important}',
        '.ac-actions+.kind{margin-inline-start:10px!important;vertical-align:middle!important}',
        '@media (max-width:820px){',
        '.ac-actions{display:inline-flex!important;flex-wrap:nowrap!important;gap:8px!important;margin-top:14px!important;vertical-align:middle!important}',
        '.ac-actions .ac-btn{flex:0 0 36px!important;width:36px!important;min-width:36px!important;max-width:36px!important;height:36px!important;min-height:36px!important;max-height:36px!important;padding:0!important;line-height:0!important;gap:0!important;border-radius:9px!important;justify-content:center!important;overflow:hidden!important}',
        '.ac-actions .ac-btn svg{width:18px!important;height:18px!important}',
        '.ac-actions .ac-btn--ghost{background:#fff!important;border:1px solid #d8dee8!important;color:#12263A!important;text-decoration:none!important}',
        '.ac-actions .fav-txt{display:none!important}',
        '}',
        '@media (min-width:821px){',
        '.ac-actions .ac-btn svg{width:17px!important;height:17px!important}',
        '.ac-actions .ac-btn{padding-left:12px!important;padding-right:12px!important;gap:6px!important}',
        '}'
      ].join('\n');
      document.head.appendChild(st);
    }
  }


  /* ===== ١.٦) الكتالوج: حيط التصنيفات — سطرين كاملين + «كل التصنيفات» ===== */
  function chips() {
    var box = document.querySelector('.chips');
    if (!box) return;
    var first = box.querySelector('.chip');
    if (!first || !/^الكل/.test((first.textContent || '').trim())) return;   /* صفحة الكتالوج بس */
    if (box.getAttribute('data-ac-chips')) return;
    box.setAttribute('data-ac-chips', '1');
    if (!document.getElementById('ac-chips-css')) {
      var st = document.createElement('style');
      st.id = 'ac-chips-css';
      st.textContent = [
        '.ac-chips-more{display:inline-flex;align-items:center;gap:7px;min-height:40px;padding:0 16px;margin:0 0 10px;',
        'border-radius:999px;border:1px solid #B08D57;background:#fff;color:#12263A;',
        'font:700 13.5px/1 "IBM Plex Sans Arabic",system-ui,sans-serif;cursor:pointer}',
        '.ac-chips-more:hover{background:#F7F5F0}',
        '.ac-chips-more svg{width:14px;height:14px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round;transition:transform .18s}',
        '.ac-chips-more[aria-expanded="true"] svg{transform:rotate(180deg)}'
      ].join('\n');
      document.head.appendChild(st);
    }
    var all = [].slice.call(box.querySelectorAll('.chip'));
    var n = all.length;
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'ac-chips-more';
    btn.setAttribute('aria-expanded', 'false');
    btn.innerHTML = '<span>كل التصنيفات (' + n + ')</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>';
    box.parentNode.insertBefore(btn, box);
    var open = false;
    /* سطرين كاملين بالظبط: بنخفي شيبس الصف التالت ورايح — مفيش قص ولا تلاشي ولا شيب مقطوع */
    var layout = function () {
      all.forEach(function (c) { c.style.removeProperty('display'); });
      /* على الديسكتوب مفيش قص ولا زرار: كل التصنيفات ظاهرة (التوفير هناك ٠.٠٥ شاشة مش مستاهل إخفاء ٧ تصنيفات) */
      if (window.innerWidth > 820) { btn.style.display = 'none'; return; }
      if (open) { btn.style.display = ''; return; }
      /* السطور بتتحسب بمجموعة (tolerance ١٠px) لأن الشيب اللي بيلف على سطرين بيرتفع/بينزل شوية */
      var tops = all.map(function (c) { return Math.round(c.getBoundingClientRect().top); }).sort(function (a, b) { return a - b; });
      var rows = [];
      tops.forEach(function (t) { if (!rows.length || t - rows[rows.length - 1] > 10) rows.push(t); });
      if (rows.length <= 2) { btn.style.display = 'none'; return; }   /* سطرين أو أقل: مفيش زرار */
      btn.style.display = '';
      var cutoff = rows[1] + 10;
      all.forEach(function (c) {
        if (Math.round(c.getBoundingClientRect().top) > cutoff) c.style.display = 'none';
      });
      return all.length - all.filter(function (c) { return c.style.display === 'none'; }).length;
    };
    btn.addEventListener('click', function () {
      open = btn.getAttribute('aria-expanded') !== 'true';
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.querySelector('span').textContent = open ? 'أقل' : 'كل التصنيفات (' + n + ')';
      layout();
    });
    /* لو القياس طلع أقل من سطرين كاملين (٣ شيب أو أقل) بسبب إعادة تخطيط، نعيد المحاولة على الفريم اللي بعده */
    var run = function (tries) {
      var vis = layout();
      if (tries > 0 && !open && window.innerWidth <= 820 && typeof vis === 'number' && vis < 4 && all.length > 8) {
        requestAnimationFrame(function () { run(tries - 1); });
      }
    };
    run(3);
    /* إعادة الحساب بعد ما المتصفح يستقر على العرض الجديد (مش أثناء التحوّل) */
    var rt = 0, lastW = box.clientWidth;
    var settle = function () {
      if (rt) clearTimeout(rt);
      rt = setTimeout(function () {
        requestAnimationFrame(function () { requestAnimationFrame(function () {
          lastW = box.clientWidth; run(3);
        }); });
      }, 200);
    };
    window.addEventListener('resize', settle, { passive: true });
    window.addEventListener('orientationchange', settle, { passive: true });
    if (window.ResizeObserver) {
      new ResizeObserver(function () {
        if (Math.abs(box.clientWidth - lastW) > 1) settle();
      }).observe(box);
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

  function boot() { try { contractHero(); } catch (e) {} try { bar(); } catch (e) {} try { catalog(); } catch (e) {} try { chips(); } catch (e) {} }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
