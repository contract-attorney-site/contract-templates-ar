/* assets/contract-builder.js — مولّد عقد العمل التفاعلي (نسخة أولى: عقد عمل بدوام كامل)
   النص القانوني كله من CB_DATA (assets/contract-builder-data.js) المنقول حرفيًا من full-time.html.
   لا يُنشئ هذا الملف أي بنود، ولا يرسل أي بيانات ولا يخزّنها: كل شيء داخل الصفحة وفي الذاكرة فقط. */
(function () {
  'use strict';

  var D = window.CB_DATA;
  if (!D) { return; }

  var DISCLAIMER = (window.CB_CONTRACT && window.CB_CONTRACT.disclaimer) ||
    'هذا النموذج استرشادي وليس رأيًا قانونيًا. يُعدَّل بحسب عقد العمل والنظام المطبَّق قبل التقديم.';

  /* ================= إعداد العقد ================= */
  /* كل عقد = ملف إعداد مستقل (window.CB_CONTRACT) + ملف نص (window.CB_DATA).
     لو مفيش إعداد محمَّل، بنستخدم إعداد «عقد عمل بدوام كامل» الافتراضي — نفس السلوك القديم حرفيًا. */
  var LIB = {
    arDigits: arDigits, numWords: numWords, monthsText: monthsText,
    fmtDate: fmtDate, todayISO: todayISO, addMonths: addMonths, convDigits: convDigits
  };

  var DEFAULT_CFG = {
    id: 'full-time',
    questions: [
      { id: 'employer', label: 'اسم صاحب العمل', type: 'text', req: true,
        ph: 'شركة / مؤسسة / اسم شخص',
        hint: 'يُكتب في صدر العقد كطرف أول، اكتبه كما هو في السجل أو البطاقة.' },
      { id: 'worker', label: 'اسم العامل', type: 'text', req: true,
        ph: 'الاسم كما في بطاقة الهوية',
        hint: 'العقد يُنسب إلى هذا الاسم في كل بند وفي صفحة التوقيع.' },
      { id: 'job', label: 'المسمى الوظيفي', type: 'text', req: true,
        hint: 'يُكتب في بند الوظيفة وفي الملحق، وكلما كان أدق قلّ الخلاف على المهام.' },
      { id: 'wage', label: 'الأجر الشهري', type: 'digits', req: true, ph: '15000',
        hint: 'بالأرقام فقط؛ العقد يكتبه رقمًا وبالحروف معًا، والعملة تبقى فراغًا.' },
      { id: 'months', label: 'مدة العقد بالأشهر', type: 'digits', req: true, ph: '12', val: '12',
        hint: 'تاريخ الانتهاء يُحسب تلقائيًا من تاريخ البداية ومن هذه المدة.' },
      { id: 'start', label: 'تاريخ بداية العمل', type: 'date', req: true,
        hint: 'تاريخ المباشرة الفعلي، وهو الأساس في المدة التجريبية والإجازات.' },
      { id: 'workplace', label: 'مكان العمل', type: 'text', req: false,
        hint: 'المدينة أو الفرع الذي يعمل فيه. اتركه فارغًا إذا لم يُحدَّد بعد.' },
      { id: 'hours', label: 'ساعات العمل الأسبوعية', type: 'text', req: false, ph: '٤٨ ساعة على ٦ أيام',
        hint: 'اتركه فارغًا إذا كانت اللائحة الداخلية هي التي تحدد الساعات.' }
    ],
    names: function (a) {
      return { p1: a.employer || '.............', p2: a.worker || '.............' };
    },
    coverLine: function (a, L) {
      return 'المسمى الوظيفي: ' + (a.job || '.............') + ' — تاريخ التحرير: ' + L.fmtDate(L.todayISO());
    },
    tokens: function (a, L) {
      var wageNum = (+a.wage || 0);
      var months = (+a.months || 0);
      return {
        '{{today}}': L.fmtDate(L.todayISO()),
        '{{employer}}': L.convDigits(a.employer || '.............'),
        '{{worker}}': L.convDigits(a.worker || '.............'),
        '{{job}}': L.convDigits(a.job || '.............'),
        '{{wageNum}}': wageNum ? L.arDigits(wageNum) : '.............',
        '{{wageWords}}': wageNum ? L.numWords(wageNum) : '.............',
        '{{duration}}': months ? L.monthsText(months) : '.............',
        '{{startDate}}': a.start ? L.fmtDate(a.start) : '.............',
        '{{endDate}}': (a.start && months) ? L.fmtDate(L.addMonths(a.start, months)) : '.............',
        '{{workplace}}': L.convDigits(a.workplace || '.............'),
        '{{hours}}': L.convDigits(a.hours || '.............')
      };
    }
  };

  var CFG = (window.CB_CONTRACT && window.CB_CONTRACT.questions) ? window.CB_CONTRACT : DEFAULT_CFG;
  var QS = CFG.questions;
  function LB(k, d) { var L = (window.CB_DATA && window.CB_DATA.labels) || {}; return L[k] || d; }

  /* ================= أدوات ================= */
  /* تطبيع الإدخال الرقمي: هندية وفارسية ← إنجليزية، وشفط الفواصل والمسافات */
  var AR2EN = { '\u0660':'0','\u0661':'1','\u0662':'2','\u0663':'3','\u0664':'4','\u0665':'5','\u0666':'6','\u0667':'7','\u0668':'8','\u0669':'9',
                '\u06F0':'0','\u06F1':'1','\u06F2':'2','\u06F3':'3','\u06F4':'4','\u06F5':'5','\u06F6':'6','\u06F7':'7','\u06F8':'8','\u06F9':'9' };
  function convDigits(v) {
    return String(v).replace(/[0-9]/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'.charAt(+d); });
  }
  function normalizeDigits(raw) {
    var s = String(raw == null ? '' : raw)
      .replace(/[\u0660-\u0669\u06F0-\u06F9]/g, function (ch) { return AR2EN[ch] || ch; })
      .replace(/[\u066C\u060C,\s\u00A0\u2009\u202F]/g, '');
    return s.replace(/^0+(?=[0-9])/, '');
  }
  function arDigits(v) {
    return String(v).replace(/[0-9]/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'[+d]; });
  }
  function esc(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function fmtDate(iso) {
    if (!iso) { return ''; }
    var p = String(iso).split('-');
    if (p.length !== 3 || !/^\d{4}$/.test(p[0])) { return String(iso); }
    return arDigits(p[2]) + '/' + arDigits(p[1]) + '/' + arDigits(p[0]);
  }
  function todayISO() {
    var d = new Date();
    return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate());
  }
  function addMonths(iso, months) {
    if (!iso || !months) { return ''; }
    var p = String(iso).split('-');
    if (p.length !== 3 || !/^\d{4}$/.test(p[0])) { return ''; }
    var y = +p[0], m = +p[1] - 1, d = +p[2];
    var t = new Date(y, m + months, d);
    if (t.getDate() !== d) { t.setDate(0); }
    return t.getFullYear() + '-' + pad2(t.getMonth() + 1) + '-' + pad2(t.getDate());
  }

  /* أرقام بالحروف (١ إلى ٩٩٩٩٩٩) */
  var ONES = ['', 'واحد', 'اثنان', 'ثلاثة', 'أربعة', 'خمسة', 'ستة', 'سبعة', 'ثمانية', 'تسعة'];
  var TEENS = ['عشرة', 'أحد عشر', 'اثنا عشر', 'ثلاثة عشر', 'أربعة عشر', 'خمسة عشر',
    'ستة عشر', 'سبعة عشر', 'ثمانية عشر', 'تسعة عشر'];
  var TENS = ['', '', 'عشرون', 'ثلاثون', 'أربعون', 'خمسون', 'ستون', 'سبعون', 'ثمانون', 'تسعون'];
  var HUND = ['', 'مئة', 'مئتان', 'ثلاثمئة', 'أربعمئة', 'خمسمئة', 'ستمئة', 'سبعمئة', 'ثمانمئة', 'تسعمئة'];

  function under100(n) {
    if (n < 10) { return ONES[n]; }
    if (n < 20) { return TEENS[n - 10]; }
    var u = n % 10, t = Math.floor(n / 10);
    return u ? ONES[u] + ' و' + TENS[t] : TENS[t];
  }
  function under1000(n) {
    var h = Math.floor(n / 100), r = n % 100, out = HUND[h];
    if (!r) { return out; }
    return out ? out + ' و' + under100(r) : under100(r);
  }
  function numWords(n) {
    n = Math.floor(Math.abs(+n || 0));
    if (n === 0) { return 'صفر'; }
    var G = [
      { v: 1e9, one: 'مليار', two: 'ملياران', few: 'مليارات', many: 'مليارًا' },
      { v: 1e6, one: 'مليون', two: 'مليونان', few: 'ملايين', many: 'مليونًا' },
      { v: 1e3, one: 'ألف', two: 'ألفان', few: 'آلاف', many: 'ألفًا' }
    ];
    var parts = [];
    for (var i = 0; i < G.length; i++) {
      var g = G[i], c = Math.floor(n / g.v);
      n = n % g.v;
      if (!c) { continue; }
      if (c === 1) { parts.push(g.one); }
      else if (c === 2) { parts.push(g.two); }
      else if (c <= 10) { parts.push(under1000(c) + ' ' + g.few); }
      else { parts.push(under1000(c) + ' ' + g.many); }
    }
    if (n) { parts.push(under1000(n)); }
    return parts.join(' و');
  }
  function monthsText(n) {
    n = Math.floor(+n || 0);
    if (n === 1) { return 'شهر واحد (١)'; }
    if (n === 2) { return 'شهران (٢)'; }
    var unit = (n >= 3 && n <= 10) ? 'أشهر' : 'شهرًا';
    return numWords(n) + ' (' + arDigits(n) + ') ' + unit;
  }

  /* ================= تعبئة النموذج ================= */
  function fillModel(a) {
    var tokens = CFG.tokens(a, LIB);
    var nm = CFG.names(a, LIB);
    function sub(s) {
      return String(s).replace(/\{\{[a-zA-Z]+\}\}/g, function (m) {
        return Object.prototype.hasOwnProperty.call(tokens, m) ? tokens[m] : m;
      });
    }
    return {
      title: D.title,
      meta: D.meta.map(function (r) { return [sub(r[0]), sub(r[1])]; }),
      employer: D.employer.map(function (r) { return [sub(r[0]), sub(r[1])]; }),
      worker: D.worker.map(function (r) { return [sub(r[0]), sub(r[1])]; }),
      signature: D.signature.map(function (r) { return [sub(r[0]), sub(r[1])]; }),
      clauses: D.clauses.map(function (c) {
        return { h: sub(c.h), p: c.p.map(sub) };
      }),
      annex: D.annex.map(function (r) { return [sub(r[0]), sub(r[1])]; }),
      employerName: nm.p1,
      workerName: nm.p2,
      coverLine: CFG.coverLine(a, LIB),
      disclaimer: DISCLAIMER,
      labels: D.labels || {}
    };
  }

  /* ================= معاينة HTML ================= */
  function modelToHtml(m) {
    function table(rows) {
      return '<table class="cb-t"><tbody>' + rows.map(function (r, i) {
        return i === 0
          ? '<tr class="cb-t-head"><th>' + esc(r[0]) + '</th><th>' + esc(r[1]) + '</th></tr>'
          : '<tr><th>' + esc(r[0]) + '</th><td>' + esc(r[1]) + '</td></tr>';
      }).join('') + '</tbody></table>';
    }
    var out = [];
    out.push('<h1 class="cb-doc-title">' + esc(m.title) + '</h1>');
    out.push('<h2 class="cb-doc-h2">' + LB('metaTitle','بيانات العقد') + '</h2>');
    out.push(table([['الحقل', 'البيان']].concat(m.meta)));
    out.push('<h2 class="cb-doc-h2">' + LB('party1','الطرف الأول (صاحب العمل)') + '</h2>');
    out.push(table([['الحقل', 'البيان']].concat(m.employer)));
    out.push('<h2 class="cb-doc-h2">' + LB('party2','الطرف الثاني (العامل)') + '</h2>');
    out.push(table([['الحقل', 'البيان']].concat(m.worker)));
    out.push('<h3 class="cb-doc-h3">التوقيع</h3>');
    out.push('<table class="cb-t cb-sign"><tbody>' + m.signature.map(function (r) {
      return '<tr><th>' + esc(r[0]) + '</th><td>' + esc(r[1]) + '</td></tr>';
    }).join('') + '</tbody></table>');
    m.clauses.forEach(function (c) {
      out.push('<h3 class="cb-doc-h3">' + esc(c.h) + '</h3>');
      c.p.forEach(function (p) { out.push('<p class="cb-doc-p">' + esc(p) + '</p>'); });
    });
    if (m.annex && m.annex.length) {
      out.push('<h3 class="cb-doc-h3">' + LB('annexTitle','الملحق رقم (١): بيانات الوظيفة والأجر') + '</h3>');
      out.push(table([['الحقل', 'البيان']].concat(m.annex)));
    }
    out.push('<p class="cb-doc-note">' + esc(m.disclaimer) + '</p>');
    return out.join('');
  }

  /* ================= DOCX ================= */
  var CRC_TABLE = (function () {
    var t = new Uint32Array(256);
    for (var n = 0; n < 256; n++) {
      var c = n;
      for (var k = 0; k < 8; k++) { c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1); }
      t[n] = c >>> 0;
    }
    return t;
  })();
  function crc32(buf) {
    var c = 0xFFFFFFFF;
    for (var i = 0; i < buf.length; i++) { c = CRC_TABLE[(c ^ buf[i]) & 0xFF] ^ (c >>> 8); }
    return (c ^ 0xFFFFFFFF) >>> 0;
  }
  function utf8(s) { return new TextEncoder().encode(s); }

  function zipStore(entries) {
    var chunks = [], central = [], offset = 0;
    entries.forEach(function (e) {
      var name = utf8(e.name), data = e.data, crc = crc32(data);
      var lh = new Uint8Array(30 + name.length);
      var dv = new DataView(lh.buffer);
      dv.setUint32(0, 0x04034b50, true);
      dv.setUint16(4, 20, true);
      dv.setUint16(6, 0x0800, true);
      dv.setUint16(8, 0, true);
      dv.setUint16(10, 0, true);
      dv.setUint16(12, 0, true);
      dv.setUint32(14, crc, true);
      dv.setUint32(18, data.length, true);
      dv.setUint32(22, data.length, true);
      dv.setUint16(26, name.length, true);
      dv.setUint16(28, 0, true);
      lh.set(name, 30);
      chunks.push(lh, data);
      var ch = new Uint8Array(46 + name.length);
      var cv = new DataView(ch.buffer);
      cv.setUint32(0, 0x02014b50, true);
      cv.setUint16(4, 20, true);
      cv.setUint16(6, 20, true);
      cv.setUint16(8, 0x0800, true);
      cv.setUint16(10, 0, true);
      cv.setUint16(12, 0, true);
      cv.setUint16(14, 0, true);
      cv.setUint32(16, crc, true);
      cv.setUint32(20, data.length, true);
      cv.setUint32(24, data.length, true);
      cv.setUint16(28, name.length, true);
      cv.setUint16(30, 0, true);
      cv.setUint16(32, 0, true);
      cv.setUint16(34, 0, true);
      cv.setUint16(36, 0, true);
      cv.setUint32(38, 0, true);
      cv.setUint32(42, offset, true);
      ch.set(name, 46);
      central.push(ch);
      offset += lh.length + data.length;
    });
    var cdSize = central.reduce(function (s, c) { return s + c.length; }, 0);
    var end = new Uint8Array(22);
    var ev = new DataView(end.buffer);
    ev.setUint32(0, 0x06054b50, true);
    ev.setUint16(8, entries.length, true);
    ev.setUint16(10, entries.length, true);
    ev.setUint32(12, cdSize, true);
    ev.setUint32(16, offset, true);
    var total = offset + cdSize + 22;
    var out = new Uint8Array(total), pos = 0;
    chunks.concat(central, [end]).forEach(function (c) { out.set(c, pos); pos += c.length; });
    return out;
  }

  function docxRun(text, o) {
    o = o || {};
    var sz = o.sz || 25;
    var rpr = '<w:rPr><w:rFonts w:ascii="Amiri" w:hAnsi="Amiri" w:cs="Amiri"/>' +
      (o.bold ? '<w:b/><w:bCs/>' : '') +
      (o.color ? '<w:color w:val="' + o.color + '"/>' : '') +
      '<w:sz w:val="' + sz + '"/><w:szCs w:val="' + sz + '"/><w:rtl/></w:rPr>';
    return '<w:r>' + rpr + '<w:t xml:space="preserve">' + esc(text) + '</w:t></w:r>';
  }
  function docxPara(text, o) {
    o = o || {};
    var ppr = '<w:pPr><w:bidi/>' +
      (o.align ? '<w:jc w:val="' + o.align + '"/>' : '<w:jc w:val="both"/>') +
      ((o.before || o.after || o.exact) ? '<w:spacing w:before="' + (o.before || 0) + '" w:after="' + (o.after || 0) + '"' +
        (o.exact ? ' w:line="' + o.exact + '" w:lineRule="exact"' : '') + '/>' : '') +
      (o.keepNext ? '<w:keepNext/>' : '') +
      '<w:rPr><w:rFonts w:ascii="Amiri" w:hAnsi="Amiri" w:cs="Amiri"/>' +
      (o.bold ? '<w:b/><w:bCs/>' : '') +
      (o.color ? '<w:color w:val="' + o.color + '"/>' : '') +
      '<w:sz w:val="' + (o.sz || 25) + '"/><w:szCs w:val="' + (o.sz || 25) + '"/><w:rtl/></w:rPr></w:pPr>';
    return '<w:p>' + ppr + (text ? docxRun(text, o) : '') + '</w:p>';
  }
  function docxTable(rows, opts) {
    opts = opts || {};
    var widths = opts.widths || [3600, 5400];
    var total = widths[0] + widths[1];
    var xml = '<w:tbl><w:tblPr><w:tblW w:w="' + total + '" w:type="dxa"/><w:bidiVisual/>' +
      '<w:tblBorders>' +
      ['top', 'left', 'bottom', 'right', 'insideH', 'insideV'].map(function (s) {
        return '<w:' + s + ' w:val="single" w:sz="4" w:space="0" w:color="8C8C8C"/>';
      }).join('') +
      '</w:tblBorders><w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="90" w:type="dxa"/>' +
      '<w:bottom w:w="60" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar></w:tblPr>' +
      '<w:tblGrid>' + widths.map(function (w) { return '<w:gridCol w:w="' + w + '"/>'; }).join('') + '</w:tblGrid>';
    rows.forEach(function (r, ri) {
      var last = ri === rows.length - 1;
      xml += '<w:tr><w:trPr><w:cantSplit/></w:trPr>';
      r.forEach(function (cell, i) {
        xml += '<w:tc><w:tcPr><w:tcW w:w="' + widths[i] + '" w:type="dxa"/></w:tcPr>' +
          docxPara(cell, { bold: !!opts.head && i === 0, sz: 24, align: 'start',
            keepNext: !last && !!opts.keep }) + '</w:tc>';
      });
      xml += '</w:tr>';
    });
    return xml + '</w:tbl>';
  }

  function docxCover(m) {
    var NAVY = '0B2452', GOLD = 'C9A227', CREAM = 'F6F1E3';
    /* المسافات (twips) مضبوطة على مواضع عناصر غلاف الـPDF */
    var S = { r1: 580, r2b: 287, r2a: 600, parties: 1937, cover: 726, rule3: 4955, dom: 120 };
    function p(text, sz, bold, before, after) {
      return docxPara(text, { sz: sz, bold: bold, color: CREAM, align: 'center',
        before: before || 0, after: after || 0, exact: Math.round((sz || 24) * 13.2) });
    }
    function rule(width, before, after, edge) {
      var ind = Math.round((10866 - width) / 2);
      return '<w:p><w:pPr><w:spacing w:before="' + (before || 0) + '" w:after="' + (after || 0) + '"' +
        ' w:line="20" w:lineRule="exact"/>' +
        '<w:ind w:left="' + ind + '" w:right="' + ind + '"/>' +
        '<w:pBdr><w:' + edge + ' w:val="single" w:sz="8" w:space="1" w:color="' + GOLD + '"/></w:pBdr>' +
        '<w:rPr><w:sz w:val="2"/><w:szCs w:val="2"/></w:rPr></w:pPr></w:p>';
    }
    var inner = rule(4400, S.r1, 0, 'bottom') +
      p(m.title, 64, true, S.r2b, S.r2a) +
      rule(4400, 0, S.parties, 'top') +
      p(LB('party1','الطرف الأول (صاحب العمل)') + ': ' + m.employerName, 26, false, 0, 0) +
      p(LB('party2','الطرف الثاني (العامل)') + ': ' + m.workerName, 26, false, 0, S.cover) +
      p(m.coverLine, 24, false, 0, S.rule3) +
      rule(2400, 0, S.dom, 'top') +
      p('arabiccontracts.com', 24, true, 0, 0);
    var frame = '<w:tbl><w:tblPr><w:tblW w:w="10866" w:type="dxa"/>' +
      '<w:tblBorders>' + ['top', 'left', 'bottom', 'right'].map(function (b) {
        return '<w:' + b + ' w:val="double" w:sz="24" w:space="0" w:color="' + GOLD + '"/>';
      }).join('') + '</w:tblBorders>' +
      '<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="0" w:type="dxa"/>' +
      '<w:bottom w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar></w:tblPr>' +
      '<w:tblGrid><w:gridCol w:w="10866"/></w:tblGrid>' +
      '<w:tr><w:trPr><w:trHeight w:val="15800" w:hRule="exact"/></w:trPr>' +
      '<w:tc><w:tcPr><w:tcW w:w="10866" w:type="dxa"/>' +
      '<w:tcMar><w:top w:w="2454" w:type="dxa"/></w:tcMar><w:vAlign w:val="top"/></w:tcPr>' +
      inner + '</w:tc></w:tr></w:tbl>';
    /* الكحلي: جدول بعرض الصفحة وارتفاعها يلف الصفحة، والإطار الذهبي جواه على ٢٦pt من الحرف */
    return '<w:tbl><w:tblPr><w:tblW w:w="11906" w:type="dxa"/>' +
      '<w:tblBorders>' + ['top', 'left', 'bottom', 'right'].map(function (b) {
        return '<w:' + b + ' w:val="none" w:sz="0" w:space="0" w:color="auto"/>';
      }).join('') + '</w:tblBorders>' +
      '<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="0" w:type="dxa"/>' +
      '<w:bottom w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar></w:tblPr>' +
      '<w:tblGrid><w:gridCol w:w="11906"/></w:tblGrid>' +
      '<w:tr><w:trPr><w:trHeight w:val="16800" w:hRule="exact"/></w:trPr>' +
      '<w:tc><w:tcPr><w:tcW w:w="11906" w:type="dxa"/>' +
      '<w:shd w:val="clear" w:color="auto" w:fill="' + NAVY + '"/>' +
      '<w:tcMar><w:top w:w="520" w:type="dxa"/><w:left w:w="520" w:type="dxa"/>' +
      '<w:bottom w:w="0" w:type="dxa"/><w:right w:w="520" w:type="dxa"/></w:tcMar>' +
      '<w:vAlign w:val="top"/></w:tcPr>' +
      '<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/>' +
      '<w:rPr><w:sz w:val="2"/><w:szCs w:val="2"/></w:rPr></w:pPr></w:p>' +
      frame +
      '<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/>' +
      '<w:rPr><w:sz w:val="2"/><w:szCs w:val="2"/></w:rPr></w:pPr></w:p>' +
      '</w:tc></w:tr></w:tbl>';
  }

  function buildDocx(m) {
    var body = [];
    var sectCover = '<w:sectPr><w:type w:val="nextPage"/>' +
      '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="0" w:right="0" w:bottom="0" w:left="0" ' +
      'w:header="240" w:footer="240" w:gutter="0"/><w:bidi/></w:sectPr>';
    body.push(docxCover(m));
    body.push('<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/>' +
      '<w:shd w:val="clear" w:color="auto" w:fill="0B2452"/>' +
      '<w:rPr><w:sz w:val="2"/><w:szCs w:val="2"/></w:rPr>' + sectCover + '</w:pPr></w:p>');
    body.push(docxPara(m.title, { bold: true, sz: 40, align: 'center', after: 240 }));
    body.push(docxPara(LB('metaTitle','بيانات العقد'), { bold: true, sz: 30, after: 80, keepNext: true }));
    body.push(docxTable([['الحقل', 'البيان']].concat(m.meta), { head: true }));
    body.push(docxPara('', {}));
    body.push(docxPara(LB('party1','الطرف الأول (صاحب العمل)'), { bold: true, sz: 30, after: 80, keepNext: true }));
    body.push(docxTable([['الحقل', 'البيان']].concat(m.employer), { head: true }));
    body.push(docxPara('', {}));
    body.push(docxPara(LB('party2','الطرف الثاني (العامل)'), { bold: true, sz: 30, after: 80, keepNext: true }));
    body.push(docxTable([['الحقل', 'البيان']].concat(m.worker), { head: true }));
    body.push(docxPara('التوقيع', { bold: true, sz: 28, before: 240, after: 100, keepNext: true }));
    body.push(docxTable(m.signature, { widths: [4500, 4500] }));
    m.clauses.forEach(function (c) {
      body.push(docxPara(c.h, { bold: true, sz: 28, before: 240, after: 100, keepNext: true }));
      c.p.forEach(function (p) { body.push(docxPara(p, { sz: 25, after: 90 })); });
    });
    if (m.annex && m.annex.length) {
      body.push(docxPara(LB('annexTitle','الملحق رقم (١): بيانات الوظيفة والأجر'), { bold: true, sz: 28, before: 240, after: 100, keepNext: true }));
      body.push(docxTable([['الحقل', 'البيان']].concat(m.annex), { head: true, keep: true }));
    }

    var sect = '<w:sectPr><w:footerReference w:type="default" r:id="rId2"/><w:pgNumType w:start="1" w:fmt="hindiNumbers"/>' +
      '<w:pgSz w:w="11906" w:h="16838"/>' +
      '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="709" w:footer="709" w:gutter="0"/>' +
      '<w:bidi/><w:docGrid w:linePitch="360"/></w:sectPr>';

    var doc = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" ' +
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">' +
      '<w:body>' + body.join('') + sect + '</w:body></w:document>';

    var styles = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">' +
      '<w:docDefaults><w:rPrDefault><w:rPr>' +
      '<w:rFonts w:ascii="Amiri" w:hAnsi="Amiri" w:cs="Amiri"/><w:sz w:val="25"/><w:szCs w:val="25"/>' +
      '<w:lang w:bidi="ar-EG"/></w:rPr></w:rPrDefault>' +
      '<w:pPrDefault><w:pPr><w:bidi/><w:jc w:val="both"/><w:spacing w:line="300" w:lineRule="auto"/></w:pPr></w:pPrDefault>' +
      '</w:docDefaults>' +
      '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>' +
      '</w:styles>';

    var ct = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' +
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>' +
      '<Default Extension="xml" ContentType="application/xml"/>' +
      '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>' +
      '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>' +
      '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>' +
      '<Override PartName="/word/footer2.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>' +
      '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>' +
      '</Types>';

    var rels = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
      '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>' +
      '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>' +
      '</Relationships>';

    var docRels = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
      '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>' +
      '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>' +
      '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer2.xml"/>' +
      '</Relationships>';

    var core = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" ' +
      'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" ' +
      'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">' +
      '<dc:title>' + esc(m.title) + '</dc:title>' +
      '<dc:creator>محامي عقود — arabiccontracts.com</dc:creator>' +
      '</cp:coreProperties>';

    var rprF = '<w:rPr><w:rFonts w:ascii="Amiri" w:hAnsi="Amiri" w:cs="Amiri"/><w:sz w:val="18"/><w:szCs w:val="18"/>' +
      '<w:rtl/><w:lang w:val="ar-EG" w:bidi="ar-EG"/></w:rPr>';
    var footerNum = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">' +
      '<w:p><w:pPr><w:bidi/><w:jc w:val="center"/></w:pPr>' +
      '<w:r>' + rprF + '<w:t xml:space="preserve">صفحة </w:t></w:r>' +
      '<w:fldSimple w:instr=" PAGE "><w:r>' + rprF + '<w:t>1</w:t></w:r></w:fldSimple>' +
      '</w:p></w:ftr>';
    var footerEmpty = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:pPr><w:bidi/></w:pPr></w:p></w:ftr>';

    return zipStore([
      { name: '[Content_Types].xml', data: utf8(ct) },
      { name: '_rels/.rels', data: utf8(rels) },
      { name: 'docProps/core.xml', data: utf8(core) },
      { name: 'word/document.xml', data: utf8(doc) },
      { name: 'word/_rels/document.xml.rels', data: utf8(docRels) },
      { name: 'word/styles.xml', data: utf8(styles) },
      { name: 'word/footer1.xml', data: utf8(footerNum) },
      { name: 'word/footer2.xml', data: utf8(footerEmpty) }
    ]);
  }

  /* ================= PDF: نص عربي حقيقي بخط أميري مضمّن ================= */
  /* أميري مضمّن داخل الملف، والتشكيل العربي يتم هنا (أشكال الحروف + لام-ألف)،
     ثم يُكتب النص كمعرّفات حروف Identity-H، فالنص في الـPDF قابل للتحديد
     والنسخ والبحث ويُنسخ عربيًا صحيحًا. */
  var PW = 595.28, PH = 841.89, MGX = 56, MGT = 64, MGB = 62;
  var GOLD_RGB = [0.788, 0.635, 0.357];
  var NAVY_RGB = [0.043, 0.141, 0.322];
  var CREAM_RGB = [0.965, 0.945, 0.890];

  var AR = {
    0x0621: [0xFE80, 0, 0, 0],
    0x0622: [0xFE81, 0xFE82, 0, 0],
    0x0623: [0xFE83, 0xFE84, 0, 0],
    0x0624: [0xFE85, 0xFE86, 0, 0],
    0x0625: [0xFE87, 0xFE88, 0, 0],
    0x0626: [0xFE89, 0xFE8A, 0xFE8B, 0xFE8C],
    0x0627: [0xFE8D, 0xFE8E, 0, 0],
    0x0628: [0xFE8F, 0xFE90, 0xFE91, 0xFE92],
    0x0629: [0xFE93, 0xFE94, 0, 0],
    0x062A: [0xFE95, 0xFE96, 0xFE97, 0xFE98],
    0x062B: [0xFE99, 0xFE9A, 0xFE9B, 0xFE9C],
    0x062C: [0xFE9D, 0xFE9E, 0xFE9F, 0xFEA0],
    0x062D: [0xFEA1, 0xFEA2, 0xFEA3, 0xFEA4],
    0x062E: [0xFEA5, 0xFEA6, 0xFEA7, 0xFEA8],
    0x062F: [0xFEA9, 0xFEAA, 0, 0],
    0x0630: [0xFEAB, 0xFEAC, 0, 0],
    0x0631: [0xFEAD, 0xFEAE, 0, 0],
    0x0632: [0xFEAF, 0xFEB0, 0, 0],
    0x0633: [0xFEB1, 0xFEB2, 0xFEB3, 0xFEB4],
    0x0634: [0xFEB5, 0xFEB6, 0xFEB7, 0xFEB8],
    0x0635: [0xFEB9, 0xFEBA, 0xFEBB, 0xFEBC],
    0x0636: [0xFEBD, 0xFEBE, 0xFEBF, 0xFEC0],
    0x0637: [0xFEC1, 0xFEC2, 0xFEC3, 0xFEC4],
    0x0638: [0xFEC5, 0xFEC6, 0xFEC7, 0xFEC8],
    0x0639: [0xFEC9, 0xFECA, 0xFECB, 0xFECC],
    0x063A: [0xFECD, 0xFECE, 0xFECF, 0xFED0],
    0x0640: [0x0640, 0x0640, 0x0640, 0x0640],
    0x0641: [0xFED1, 0xFED2, 0xFED3, 0xFED4],
    0x0642: [0xFED5, 0xFED6, 0xFED7, 0xFED8],
    0x0643: [0xFED9, 0xFEDA, 0xFEDB, 0xFEDC],
    0x0644: [0xFEDD, 0xFEDE, 0xFEDF, 0xFEE0],
    0x0645: [0xFEE1, 0xFEE2, 0xFEE3, 0xFEE4],
    0x0646: [0xFEE5, 0xFEE6, 0xFEE7, 0xFEE8],
    0x0647: [0xFEE9, 0xFEEA, 0xFEEB, 0xFEEC],
    0x0648: [0xFEED, 0xFEEE, 0, 0],
    0x0649: [0xFEEF, 0xFEF0, 0, 0],
    0x064A: [0xFEF1, 0xFEF2, 0xFEF3, 0xFEF4],
    0x0671: [0xFB50, 0xFB51, 0, 0]
  };
  var LIG = { 0x0622: [0xFEF5, 0xFEF6], 0x0623: [0xFEF7, 0xFEF8], 0x0625: [0xFEF9, 0xFEFA], 0x0627: [0xFEFB, 0xFEFC] };
  var JOINS_NEXT = {};
  Object.keys(AR).forEach(function (k) { if (AR[k][2]) { JOINS_NEXT[k] = 1; } });

  var fontCache = null;
  function loadFonts() {
    if (fontCache) { return fontCache; }
    if (!window.AMIRI) { return Promise.reject(new Error('no-metrics')); }
    fontCache = Promise.all(['regular', 'bold'].map(function (w) {
      return fetch('/fonts/amiri-pdf-' + w + '.ttf').then(function (r) {
        if (!r.ok) { throw new Error('font-' + w); }
        return r.arrayBuffer();
      }).then(function (b) { return new Uint8Array(b); });
    })).then(function (arr) {
      return { regular: arr[0], bold: arr[1], metrics: window.AMIRI };
    });
    return fontCache;
  }

  function metric(cp, bold, size) {
    var t = window.AMIRI[bold ? 'bold' : 'regular'][cp];
    if (!t) { return { gid: 0, w: 0.5 * size, w1000: 500 }; }
    return { gid: t[0], w: t[1] * size / window.AMIRI.upem, w1000: t[1] };
  }

  var MARK_CENTER = { 1611: 240, 1612: 242, 1613: 240, 1614: 253, 1615: 249, 1616: 253, 1617: 196,
    1618: 176, 1619: -3, 1620: -4, 1621: -4, 1622: 163, 1623: 251, 1624: 191, 1625: 272, 1626: -1,
    1627: 4, 1628: 110, 1629: 250, 1630: 253, 1631: -73, 1648: 163 };
  function isMark(cp) {
    return (cp >= 0x064B && cp <= 0x065F) || cp === 0x0670 || (cp >= 0x06D6 && cp <= 0x06ED) ||
      cp === 0x0653 || cp === 0x0654 || cp === 0x0655;
  }
  function shapeLogical(str) {
    var chars = Array.from(String(str));
    var out = [];
    for (var i = 0; i < chars.length; i++) {
      var cp = chars[i].codePointAt(0);
      var j = i + 1;
      while (j < chars.length && isMark(chars[j].codePointAt(0))) { j++; }
      var next = j < chars.length ? chars[j].codePointAt(0) : 0;
      var k = i - 1;
      while (k >= 0 && isMark(chars[k].codePointAt(0))) { k--; }
      var prevJoins = k >= 0 && JOINS_NEXT[chars[k].codePointAt(0)];
      if (isMark(cp)) { out.push({ cp: cp, base: chars[i] }); continue; }
      var form = AR[cp];
      if (!form) { out.push({ cp: cp, base: chars[i] }); continue; }
      if (cp === 0x0644 && LIG[next]) {
        out.push({ cp: prevJoins ? LIG[next][1] : LIG[next][0], base: chars[i + 1] + 'ل' });
        i++;
        continue;
      }
      var canNext = !!form[2] && j < chars.length;
      var idx = prevJoins && canNext ? 3 : (prevJoins ? 1 : (canNext ? 2 : 0));
      out.push({ cp: form[idx] || form[0], base: chars[i] });
    }
    return out;
  }

  function isRtlCp(cp) {
    if (cp >= 0x0660 && cp <= 0x0669) { return false; }
    if (cp >= 0x06F0 && cp <= 0x06F9) { return false; }
    return (cp >= 0x0600 && cp <= 0x06FF) || (cp >= 0xFE70 && cp <= 0xFEFC) ||
      cp === 0x060C || cp === 0x061B || cp === 0x061F;
  }
  function isLtrCp(cp) {
    return (cp >= 0x30 && cp <= 0x39) || (cp >= 0x41 && cp <= 0x5A) || (cp >= 0x61 && cp <= 0x7A) ||
      (cp >= 0x0660 && cp <= 0x0669) || (cp >= 0x06F0 && cp <= 0x06F9);
  }
  var MIRROR = { 0x28: 0x29, 0x29: 0x28, 0x5B: 0x5D, 0x5D: 0x5B, 0x7B: 0x7D, 0x7D: 0x7B, 0x3C: 0x3E, 0x3E: 0x3C };

  function visualOrder(items) {
    var runs = [], cur = null, i0, j0;
    /* اتجاه كل حرف، ثم حل المحايدات (المسافات) بقاعدة UAX#9 N1/N2:
       لو الحرفان القويان حوالين المحايد بنفس الاتجاه يأخذه، وإلا يأخذ اتجاه الفقرة (R).
       بدون كده المسافة بين رقم عربي ونص عربي تتلزق في الترتيب المرئي وتضيع عند النسخ. */
    var dirs = [];
    for (i0 = 0; i0 < items.length; i0++) {
      var c0 = items[i0].cp;
      dirs.push(isRtlCp(c0) ? 'R' : (isLtrCp(c0) ? 'L' : 'N'));
    }
    for (i0 = 0; i0 < dirs.length; i0++) {
      if (dirs[i0] !== 'N') { continue; }
      var prev = 'R', next = 'R';
      for (j0 = i0 - 1; j0 >= 0; j0--) { if (dirs[j0] !== 'N') { prev = dirs[j0]; break; } }
      for (j0 = i0 + 1; j0 < dirs.length; j0++) { if (dirs[j0] !== 'N') { next = dirs[j0]; break; } }
      dirs[i0] = (prev === next) ? prev : 'R';
    }
    for (i0 = 0; i0 < items.length; i0++) {
      var d = dirs[i0];
      if (!cur || cur.dir !== d) { cur = { dir: d, items: [] }; runs.push(cur); }
      cur.items.push(items[i0]);
    }
    var out = [];
    for (var r = runs.length - 1; r >= 0; r--) {
      var k;
      if (runs[r].dir === 'R') {
        for (k = runs[r].items.length - 1; k >= 0; k--) {
          out.push({ cp: MIRROR[runs[r].items[k].cp] || runs[r].items[k].cp, base: runs[r].items[k].base });
        }
      } else {
        for (k = 0; k < runs[r].items.length; k++) { out.push(runs[r].items[k]); }
      }
    }
    return out;
  }

  function measure(str, size, bold) {
    var v = visualOrder(shapeLogical(str)), w = 0;
    for (var i = 0; i < v.length; i++) { w += metric(v[i].cp, bold, size).w; }
    return w;
  }

  function wrapLines(str, size, bold, maxW) {
    var words = String(str).replace(/\s+/g, ' ').trim().split(' '), lines = [], line = '';
    for (var i = 0; i < words.length; i++) {
      var t = line ? line + ' ' + words[i] : words[i];
      if (measure(t, size, bold) <= maxW || !line) { line = t; }
      else { lines.push(line); line = words[i]; }
    }
    if (line) { lines.push(line); }
    return lines;
  }

  function hex4(n) { var s = n.toString(16).toUpperCase(); while (s.length < 4) { s = '0' + s; } return s; }
  function num(n) { return String(Math.round(n * 100) / 100); }
  function rgb(c) { return c[0] + ' ' + c[1] + ' ' + c[2]; }

  function PdfCanvas(used) {
    this.pages = [];
    this.used = used;
    this.cur = null;
    this.y = 0;
  }
  PdfCanvas.prototype.newPage = function () {
    this.cur = [];
    this.pages.push(this.cur);
    this.y = MGT;
  };
  PdfCanvas.prototype.op = function (s) { this.cur.push(s); };
  PdfCanvas.prototype.room = function (h) { return this.y + h <= PH - MGB; };

  PdfCanvas.prototype.text = function (str, o) {
    o = o || {};
    var size = o.size || 11, bold = !!o.bold, lh = (o.lh || 1.6) * size;
    var xRight = o.xRight == null ? PW - MGX : o.xRight;
    var maxW = o.maxW || (xRight - MGX);
    var lines = wrapLines(str, size, bold, maxW);
    var weight = bold ? 'bold' : 'regular';
    for (var i = 0; i < lines.length; i++) {
      if (!this.room(lh)) { this.newPage(); if (o.xRight != null) { this.y = MGT; } }
      var v = visualOrder(shapeLogical(lines[i]));
      var hex = '', w = 0;
      for (var k = 0; k < v.length; k++) {
        var mt = metric(v[k].cp, bold, size);
        hex += hex4(mt.gid);
        w += mt.w;
        if (!this.used[weight][mt.gid]) { this.used[weight][mt.gid] = { base: v[k].base, w: mt.w1000 }; }
      }
      if (!hex) { this.y += lh; continue; }
      var x = o.align === 'center' ? (PW - w) / 2 : xRight - w;
      var base = PH - this.y - size * 0.82;
      this.op(rgb(o.color || [0, 0, 0]) + ' rg');
      var hasMark = false;
      for (var q = 0; q < v.length; q++) { if (isMark(v[q].cp)) { hasMark = true; break; } }
      if (!hasMark) {
        this.op('BT /F' + (bold ? 2 : 1) + ' ' + num(size) + ' Tf ' + num(x) + ' ' + num(base) + ' Td <' + hex + '> Tj ET');
      } else {
        var xs = [], xx = 0, m;
        for (m = 0; m < v.length; m++) {
          var mm = metric(v[m].cp, bold, size);
          xs.push(xx);
          if (!isMark(v[m].cp)) { xx += mm.w; }
        }
        for (m = 0; m < v.length; m++) {
          if (!isMark(v[m].cp)) { continue; }
          var b = m + 1;
          while (b < v.length && isMark(v[b].cp)) { b++; }
          if (b >= v.length) { b = m - 1; while (b > 0 && isMark(v[b].cp)) { b--; } }
          if (b < 0 || b >= v.length || isMark(v[b].cp)) { continue; }
          var bw = metric(v[b].cp, bold, size).w;
          var cen = (MARK_CENTER[v[m].cp] || 250) * size / 1000;
          xs[m] = xs[b] + bw / 2 - cen;
        }
        var ops = [];
        for (m = 0; m < v.length; m++) {
          var mg = metric(v[m].cp, bold, size);
          if (!mg.gid) { continue; }
          ops.push('BT /F' + (bold ? 2 : 1) + ' ' + num(size) + ' Tf ' + num(x + xs[m]) + ' ' + num(base) + ' Td <' + hex4(mg.gid) + '> Tj ET');
        }
        this.op(ops.join('\n'));
      }
      this.y += lh;
    }
    this.y += (o.after || 0);
  };

  PdfCanvas.prototype.stamp = function (str, size, bold, yTop, align, color) {
    var weight = bold ? 'bold' : 'regular';
    var v = visualOrder(shapeLogical(str));
    var hex = '', w = 0;
    for (var k = 0; k < v.length; k++) {
      var mt = metric(v[k].cp, bold, size);
      hex += hex4(mt.gid);
      w += mt.w;
      if (!this.used[weight][mt.gid]) { this.used[weight][mt.gid] = { base: v[k].base, w: mt.w1000 }; }
    }
    if (!hex) { return; }
    var x = align === 'center' ? (PW - w) / 2 : PW - MGX - w;
    var base = PH - yTop - size * 0.82;
    this.op(rgb(color || [0, 0, 0]) + ' rg');
    this.op('BT /F' + (bold ? 2 : 1) + ' ' + num(size) + ' Tf ' + num(x) + ' ' + num(base) + ' Td <' + hex + '> Tj ET');
  };

  PdfCanvas.prototype.rect = function (x, y, w, h, fill, stroke, lw) {
    if (fill) { this.op(rgb(fill) + ' rg'); }
    if (stroke) { this.op(rgb(stroke) + ' RG ' + num(lw || 0.7) + ' w'); }
    this.op(num(x) + ' ' + num(PH - y - h) + ' ' + num(w) + ' ' + num(h) + ' re ' +
      (fill && stroke ? 'B' : (fill ? 'f' : 'S')));
  };
  PdfCanvas.prototype.line = function (x1, y1, x2, y2, color, lw) {
    this.op(rgb(color || GOLD_RGB) + ' RG ' + num(lw || 0.7) + ' w ' +
      num(x1) + ' ' + num(PH - y1) + ' m ' + num(x2) + ' ' + num(PH - y2) + ' l S');
  };

  PdfCanvas.prototype.table = function (rows) {
    var total = PW - MGX * 2;
    var colW = [total * 0.4, total * 0.6];
    for (var r = 0; r < rows.length; r++) {
      var bold = r === 0;
      var l1 = wrapLines(rows[r][0], 10.5, bold, colW[0] - 16);
      var l2 = wrapLines(rows[r][1], 10.5, bold, colW[1] - 16);
      var h = Math.max(l1.length, l2.length) * 16 + 10;
      if (!this.room(h)) { this.newPage(); }
      var y0 = this.y;
      this.rect(MGX, y0, total, h, null, [0.72, 0.72, 0.72], 0.6);
      this.line(PW - MGX - colW[0], y0, PW - MGX - colW[0], y0 + h, [0.72, 0.72, 0.72], 0.6);
      var keepY = this.y;
      this.y = y0 + 6;
      for (var i = 0; i < l1.length; i++) {
        this.text(l1[i], { size: 10.5, bold: bold, xRight: PW - MGX - 8, maxW: colW[0] - 16, lh: 16 / 10.5 });
      }
      this.y = y0 + 6;
      for (var j = 0; j < l2.length; j++) {
        this.text(l2[j], { size: 10.5, bold: bold, xRight: PW - MGX - colW[0] - 8, maxW: colW[1] - 16, lh: 16 / 10.5 });
      }
      this.y = y0 + h + 8;
      if (keepY > this.y) { this.y = keepY; }
    }
  };

  function buildPdfLayout(model) {
    var used = { regular: {}, bold: {} };
    var cv = new PdfCanvas(used);

    /* ---- صفحة الغلاف (بدون ترقيم) ---- */
    cv.newPage();
    cv.rect(0, 0, PW, PH, NAVY_RGB);
    cv.rect(26, 26, PW - 52, PH - 52, null, GOLD_RGB, 1.4);
    cv.rect(34, 34, PW - 68, PH - 68, null, GOLD_RGB, 0.5);
    cv.y = 190;
    cv.line(PW / 2 - 110, cv.y, PW / 2 + 110, cv.y, GOLD_RGB, 0.8);
    cv.y = 215;
    cv.text(model.title, { size: 32, bold: true, align: 'center', lh: 1.6, color: CREAM_RGB });
    cv.y += 10;
    cv.line(PW / 2 - 110, cv.y, PW / 2 + 110, cv.y, GOLD_RGB, 0.8);
    cv.y = 380;
    cv.text(LB('party1','الطرف الأول (صاحب العمل)') + ': ' + model.employerName, { size: 13, align: 'center', lh: 1.9, color: CREAM_RGB });
    cv.text(LB('party2','الطرف الثاني (العامل)') + ': ' + model.workerName, { size: 13, align: 'center', lh: 1.9, color: CREAM_RGB });
    cv.y += 24;
    cv.text(model.coverLine, { size: 12, align: 'center', lh: 1.9, color: CREAM_RGB });
    cv.y = PH - 130;
    cv.line(PW / 2 - 60, cv.y, PW / 2 + 60, cv.y, GOLD_RGB, 0.5);
    cv.y = PH - 112;
    cv.text('arabiccontracts.com', { size: 12, bold: true, align: 'center', color: GOLD_RGB });

    /* ---- صفحات العقد ---- */
    cv.newPage();
    cv.text(model.title, { size: 19, bold: true, align: 'center', after: 4, lh: 1.4 });
    cv.text(LB('metaTitle','بيانات العقد'), { size: 12.5, bold: true, after: 3 });
    cv.table([['الحقل', 'البيان']].concat(model.meta));
    cv.text(LB('party1','الطرف الأول (صاحب العمل)'), { size: 12.5, bold: true, after: 3 });
    cv.table([['الحقل', 'البيان']].concat(model.employer));
    cv.text(LB('party2','الطرف الثاني (العامل)'), { size: 12.5, bold: true, after: 3 });
    cv.table([['الحقل', 'البيان']].concat(model.worker));
    cv.text('التوقيع', { size: 12.5, bold: true, after: 3 });
    cv.table(model.signature);
    model.clauses.forEach(function (c) {
      cv.y += 8;
      cv.text(c.h, { size: 12, bold: true, after: 3, lh: 1.4 });
      c.p.forEach(function (p) { cv.text(p, { size: 11, after: 4 }); });
    });
    cv.y += 8;
    if (model.annex && model.annex.length) {
      cv.text(LB('annexTitle','الملحق رقم (١): بيانات الوظيفة والأجر'), { size: 12, bold: true, after: 4, lh: 1.4 });
      cv.table([['الحقل', 'البيان']].concat(model.annex));
    }

    /* ---- ترقيم الصفحات: الغلاف مستثنى ---- */
    var count = cv.pages.length;
    var total = count - 1;
    for (var i = 1; i < count; i++) {
      cv.cur = cv.pages[i];
      cv.stamp('صفحة ' + arDigits(i) + ' من ' + arDigits(total), 9, false, PH - 40, 'center');
    }
    cv.cur = cv.pages[0];
    return { pages: cv.pages, used: used };
  }

  function buildPdf(model, fonts) {
    var layout = buildPdfLayout(model);
    var objs = [];
    function add(parts) { objs.push(parts); return objs.length; }
    objs.push(null); objs.push(null); // 1: Catalog, 2: Pages

    function fontSet(weight) {
      var file = fonts[weight];
      var usedMap = layout.used[weight];
      var gids = Object.keys(usedMap).map(Number);
      var W = gids.map(function (g) { return g + ' [' + (usedMap[g].w || 600) + ']'; }).join(' ');
      var tu = [];
      gids.forEach(function (g) {
        var s = usedMap[g].base || '';
        var hex = '';
        for (var i = 0; i < s.length; i++) {
          hex += ('0000' + s.codePointAt(i).toString(16).toUpperCase()).slice(-4);
        }
        if (hex) { tu.push('<' + hex4(g) + '> <' + hex + '>'); }
      });
      var tuBody = '';
      for (var i = 0; i < tu.length; i += 100) {
        var chunk = tu.slice(i, i + 100);
        tuBody += chunk.length + ' beginbfchar\n' + chunk.join('\n') + '\nendbfchar\n';
      }
      var cmap = '/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n' +
        '/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def\n' +
        '/CMapName /Adobe-Identity-UCS def\n/CMapType 2 def\n' +
        '1 begincodespacerange\n<0000> <FFFF>\nendcodespacerange\n' + tuBody +
        'endcmap\nCMapName currentdict /CMap defineresource pop\nend\nend\n';
      var suffix = weight === 'bold' ? '-Bold' : '';
      var fileObj = add([utf8('<< /Length ' + file.length + ' /Length1 ' + file.length + ' >>\nstream\n'), file, utf8('\nendstream')]);
      var cmapBytes = utf8(cmap);
      var tuObj = add([utf8('<< /Length ' + cmapBytes.length + ' >>\nstream\n'), cmapBytes, utf8('\nendstream')]);
      var descObj = add([utf8('<< /Type /FontDescriptor /FontName /Amiri' + suffix +
        ' /Flags 4 /FontBBox [-500 -900 2000 1900] /ItalicAngle 0 /Ascent 1124 /Descent -634 /CapHeight 646 /StemV ' +
        (weight === 'bold' ? 120 : 80) + ' /FontFile2 ' + fileObj + ' 0 R >>')]);
      var cidObj = add([utf8('<< /Type /Font /Subtype /CIDFontType2 /BaseFont /Amiri' + suffix +
        ' /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >>' +
        ' /FontDescriptor ' + descObj + ' 0 R /DW 600 /W [' + W + '] /CIDToGIDMap /Identity >>')]);
      return add([utf8('<< /Type /Font /Subtype /Type0 /BaseFont /Amiri' + suffix +
        ' /Encoding /Identity-H /DescendantFonts [' + cidObj + ' 0 R] /ToUnicode ' + tuObj + ' 0 R >>')]);
    }
    var f1 = fontSet('regular');
    var f2 = fontSet('bold');
    var kids = [];
    layout.pages.forEach(function (stream) {
      var content = stream.join('\n');
      var cb = utf8(content);
      var contentObj = add([utf8('<< /Length ' + cb.length + ' >>\nstream\n'), cb, utf8('\nendstream')]);
      var pageObj = add([utf8('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ' + PW.toFixed(2) + ' ' + PH.toFixed(2) +
        '] /Resources << /Font << /F1 ' + f1 + ' 0 R /F2 ' + f2 + ' 0 R >> >> /Contents ' + contentObj + ' 0 R >>')]);
      kids.push(pageObj + ' 0 R');
    });
    objs[0] = [utf8('<< /Type /Catalog /Pages 2 0 R >>')];
    objs[1] = [utf8('<< /Type /Pages /Count ' + kids.length + ' /Kids [' + kids.join(' ') + '] >>')];

    var parts = [], offsets = [], len = 0;
    function push(d) { var b = typeof d === 'string' ? utf8(d) : d; parts.push(b); len += b.length; }
    push('%PDF-1.4\n');
    push(new Uint8Array([0x25, 0xE2, 0xE3, 0xCF, 0xD3, 0x0A]));
    objs.forEach(function (body, idx) {
      offsets.push(len);
      push((idx + 1) + ' 0 obj\n');
      body.forEach(function (x) { push(x); });
      push('\nendobj\n');
    });
    var xref = len;
    var out = 'xref\n0 ' + (objs.length + 1) + '\n0000000000 65535 f \n';
    offsets.forEach(function (off) { out += ('0000000000' + off).slice(-10) + ' 00000 n \n'; });
    out += 'trailer\n<< /Size ' + (objs.length + 1) + ' /Root 1 0 R >>\nstartxref\n' + xref + '\n%%EOF\n';
    push(out);
    var buf = new Uint8Array(len), pos = 0;
    parts.forEach(function (p) { buf.set(p, pos); pos += p.length; });
    return buf;
  }

  /* ================= التنزيل ================= */
  function download(bytes, name, mime) {
    var blob = new Blob([bytes], { type: mime });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = name;
    a.rel = 'noopener';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
  }
  function fileName(m, ext) {
    var w = (m.workerName || '').replace(/[\\/:*?"<>|]/g, '').trim();
    var base = (window.CB_DATA && window.CB_DATA.fileBase) || 'عقد عمل بدوام كامل';
    return base + (w && w.indexOf('.....') === -1 ? ' - ' + w : '') + '.' + ext;
  }

  /* ================= الواجهة ================= */
  var state = { i: 0, answers: {}, maxSeen: 0 };
  var els = {};

  function render() {
    var i = state.i;
    if (i >= QS.length) { showReview(); return; }
    var q = QS[i];
    els.intro.hidden = true;
    els.review.hidden = true;
    els.q.hidden = false;
    els.q.innerHTML =
      '<div class="cb-progress" role="progressbar" aria-valuemin="1" aria-valuemax="' + QS.length +
      '" aria-valuenow="' + (i + 1) + '" aria-label="تقدم الأسئلة">' +
      '<span style="width:' + Math.round(((i + 1) / QS.length) * 100) + '%"></span></div>' +
      '<div class="cb-step">سؤال ' + arDigits(i + 1) + ' من ' + arDigits(QS.length) + '</div>' +
      '<label class="cb-label" for="cb-in">' + esc(q.label) + (q.req ? ' <span class="cb-req">مطلوب</span>' : ' <span class="cb-opt">اختياري</span>') + '</label>' +
      '<p class="cb-hint">' + esc(q.hint) + '</p>' +
      '<input id="cb-in" class="cb-input" type="' + (q.type === 'digits' ? 'text' : q.type) + '" ' +
      (q.type === 'digits' ? 'inputmode="numeric" ' : '') +
      'placeholder="' + esc(q.ph || '') + '" value="' + esc(state.answers[q.id] || '') + '" autocomplete="off">' +
      '<p class="cb-err" id="cb-err" role="alert" hidden></p>' +
      '<div class="cb-nav">' +
      (i > 0 ? '<button type="button" class="cb-btn cb-btn--ghost" data-act="back">السابق</button>' : '<span></span>') +
      '<div class="cb-nav-right">' +
      (!q.req ? '<button type="button" class="cb-btn cb-btn--ghost" data-act="skip">تخطّي</button>' : '') +
      '<button type="button" class="cb-btn cb-btn--primary" data-act="next">' + (i === QS.length - 1 ? 'اعرض العقد' : 'التالي') + '</button>' +
      '</div></div>' +
      '<div class="cb-dots" aria-label="خطوات">' + QS.map(function (qq, k) {
        return '<button type="button" class="cb-dot' + (k === i ? ' is-on' : '') + (state.answers[qq.id] ? ' is-done' : '') +
          '" data-jump="' + k + '" aria-label="' + esc(qq.label) + '"' + (k > state.maxSeen ? ' disabled' : '') + '></button>';
      }).join('') + '</div>';

    els.q.querySelector('[data-act="next"]').addEventListener('click', next);
    var back = els.q.querySelector('[data-act="back"]');
    if (back) { back.addEventListener('click', function () { state.i--; render(); }); }
    var skip = els.q.querySelector('[data-act="skip"]');
    if (skip) { skip.addEventListener('click', function () { delete state.answers[q.id]; state.i++; state.maxSeen = Math.max(state.maxSeen, state.i); render(); }); }
    els.q.querySelectorAll('[data-jump]').forEach(function (b) {
      b.addEventListener('click', function () { saveCurrent(); state.i = +b.getAttribute('data-jump'); render(); });
    });
    var input = els.q.querySelector('#cb-in');
    input.addEventListener('input', function () { els.q.querySelector('#cb-err').hidden = true; });
    if (q.type === 'digits') {
      input.addEventListener('input', function () {
        var raw = input.value;
        var s = normalizeDigits(raw);
        if (s !== raw) { input.value = s; }
        if (!/^[0-9]*$/.test(s)) {
          var e2 = els.q.querySelector('#cb-err');
          e2.textContent = 'أرقام فقط، بدون كسور أو رموز.';
          e2.hidden = false;
        }
      });
    }
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { e.preventDefault(); next(); }
    });
    input.focus();
  }

  function saveCurrent() {
    var q = QS[state.i];
    if (!q || state.i >= QS.length) { return; }
    var input = els.q.querySelector('#cb-in');
    if (!input) { return; }
    var v = input.value.trim();
    if (q.type === 'digits' && v && !/^[0-9]+$/.test(v)) { return; }
    if ((q.type === 'number' || q.type === 'digits') && v && +v > 999999999999) { return; }
    if (v) { state.answers[q.id] = v; } else { delete state.answers[q.id]; }
  }

  function next() {
    var q = QS[state.i];
    var input = els.q.querySelector('#cb-in');
    var v = input.value.trim();
    if (q.req && !v) {
      var err = els.q.querySelector('#cb-err');
      err.textContent = 'هذا السؤال مطلوب لتكوين العقد.';
      err.hidden = false;
      input.focus();
      return;
    }
    if (q.type === 'digits' && v && !/^[0-9]+$/.test(v)) {
      var errD = els.q.querySelector('#cb-err');
      errD.textContent = 'أرقام فقط، بدون كسور أو رموز.';
      errD.hidden = false;
      input.focus();
      return;
    }
    if ((q.type === 'number' || q.type === 'digits') && v && !(+v > 0)) {
      var err2 = els.q.querySelector('#cb-err');
      err2.textContent = 'اكتب رقمًا أكبر من صفر.';
      err2.hidden = false;
      return;
    }
    if ((q.type === 'number' || q.type === 'digits') && v && +v > 999999999999) {
      var err3 = els.q.querySelector('#cb-err');
      err3.textContent = 'المبلغ أكبر من الحد المدعوم.';
      err3.hidden = false;
      input.focus();
      return;
    }
    if (v) { state.answers[q.id] = v; } else { delete state.answers[q.id]; }
    state.i++;
    state.maxSeen = Math.max(state.maxSeen, state.i);
    render();
  }

  function showReview() {
    els.intro.hidden = true;
    els.q.hidden = true;
    els.review.hidden = false;
    var m = fillModel(state.answers);
    els.preview.innerHTML = modelToHtml(m);
    els.review.scrollIntoView({ block: 'start' });
    window.scrollBy(0, -64);
    els.status.textContent = '';
  }

  function doDocx() {
    var m = fillModel(state.answers);
    els.status.textContent = 'جاري تجهيز ملف Word…';
    setTimeout(function () {
      try {
        download(buildDocx(m), fileName(m, 'docx'), 'application/vnd.openxmlformats-officedocument.wordprocessingml.document');
        els.status.textContent = 'تم تنزيل ملف Word.';
      } catch (e) {
        els.status.textContent = 'تعذّر تجهيز ملف Word على هذا المتصفح.';
      }
    }, 30);
  }

  function doPdf() {
    var m = fillModel(state.answers);
    els.status.textContent = 'جاري تجهيز ملف PDF…';
    loadFonts().then(function (fonts) {
      var bytes = buildPdf(m, fonts);
      download(bytes, fileName(m, 'pdf'), 'application/pdf');
      els.status.textContent = 'تم تنزيل ملف PDF.';
    }).catch(function () {
      els.status.textContent = 'تعذّر تجهيز ملف PDF الآن. جرّب تحديث الصفحة.';
    });
  }

  function init() {
    els.intro = document.getElementById('cb-intro');
    els.q = document.getElementById('cb-q');
    els.review = document.getElementById('cb-review');
    els.preview = document.getElementById('cb-preview');
    els.status = document.getElementById('cb-status');
    document.getElementById('cb-start').addEventListener('click', function () {
      state.i = 0; render();
    });
    document.getElementById('cb-back').addEventListener('click', function () {
      state.i = QS.length - 1; render();
    });
    document.getElementById('cb-docx').addEventListener('click', doDocx);
    document.getElementById('cb-pdf').addEventListener('click', doPdf);
    if (document.fonts && document.fonts.load) {
      document.fonts.load('400 16px Amiri').then(function () {
        document.fonts.load('700 16px Amiri');
      }).catch(function () {});
    }
  }

  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', init); }
  else { init(); }

  window.CB = { fillModel: fillModel, buildDocx: buildDocx, buildPdf: buildPdf, buildPdfLayout: buildPdfLayout, loadFonts: loadFonts, numWords: numWords };
})();
