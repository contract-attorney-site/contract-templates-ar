#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فاحص قواعد docs/STANDARDS.md على كل صفحة وكل docx.

الاستخدام:  python3 tools/check_site.py [ROOT] [--json OUT]
كود الخروج: 0 = كله سليم، 1 = فيه مخالفات، 2 = خطأ تشغيل.
"""
import os, re, sys, json, glob, hashlib, zipfile

AR = '٠١٢٣٤٥٦٧٨٩'
SITE = 'https://arabiccontracts.com'
SKIP_PAGES = {'catalog.html', 'all-templates.html', 'index.html', '404.html', 'latest.html',
              'googled47c16d407e5e39e.html'}   # ملف تحقق جوجل: نص خام مش صفحة

RULES = {
 'أ': 'هيدر الـdocx فاضي',
 'ب': 'مفيش ترخيص/شرح/دليل تعبئة جوّه الـdocx',
 'د': 'غلاف كحلي كامل بصورة + مفيش عنوان مكرر بعده',
 'هـ': 'التوقيعات آخر عنصر في الملف',
 'و': 'ترقيم الأقسام والبنود متسلسل',
 'ز': 'عدّاد «يتضمن النموذج» بالحروف ومطابق للأقسام (HTML + JSON-LD)',
 'ح': 'مفيش عنوان قسم مكرر متتالي',
 'ط': 'JSON-LD: Product + FAQPage + Breadcrumb بدون offers/سعر',
 'ي': 'الكانونيكال صح + اللينكات الداخلية والصور موجودة',
 'ك': 'مفيش تليفون/سعر كنص + زر واتساب موجود',
 'ل': 'مفيش عبارة تسويقية جوّه بلوك النص',
 'م': '?v= مطابق لهاش الملف',
 'ن': 'بنود القانون/المحاكم: مشالة من النماذج، محايدة في العقود',
 'س': 'مفيش «القانون المصري»',
 'ع': 'مفيش بند مكرر/حشو/بند غريب/طرف مش موجود',
 'ت': 'قسم «التوقيعات» مش مرقّم ومش محسوب في العدّاد',
 'عرض': 'فحص العرض (PDF): الغلاف، الفوتر لكل صفحة، الهيدر، التوقيعات، الحدود',
}

def arnum2int(s):
    return int(''.join(str(AR.index(c)) for c in s))

WORDS = {'واحد':1,'واحدة':1,'اثنان':2,'اثنين':2,'بندين':2,'ثلاثة':3,'أربعة':4,'خمسة':5,'ستة':6,
         'سبعة':7,'ثمانية':8,'تسعة':9,'عشرة':10,'أحد عشر':11,'اثنا عشر':12,'اثني عشر':12,
         'ثلاثة عشر':13,'أربعة عشر':14,'خمسة عشر':15,'ستة عشر':16,'سبعة عشر':17,'ثمانية عشر':18,
         'تسعة عشر':19,'عشرون':20,'واحد وعشرون':21,'اثنان وعشرون':22,'ثلاثة وعشرون':23,'أربعة وعشرون':24,
         'خمسة وعشرون':25,'ستة وعشرون':26,'سبعة وعشرون':27,'ثمانية وعشرون':28,'تسعة وعشرون':29,'ثلاثون':30}

# بنود قياسية صادرة عن جهة تنظيمية: «المحاكم/الاختصاص القضائي» جزء من طبيعتها
REGULATORY_STANDARD = {'standard-contractual-clauses-data-transfer'}

LIC = ['يُمنع بيعه أو نسخه', 'نموذج عام قابل للتعديل', 'دليل تعبئة الحقول']
FILLER = ['يلتزم الطرفان بالمحافظة على سرية بيانات الجهات',
          'تُرسل الإخطارات والمراسلات المتعلقة بهذا الطلب',
          'لا يُعمل بأي نص']
MARKETING = ['بدون حساب', 'حمّل الآن', 'عرض خاص', 'جاهز للتعديل',
             'أفضل نموذج', 'نسخة مميزة', 'اشترك الآن']
PRICE = [r'\d[\d.,]{2,}\s*(?:ريال|جنيه|درهم|دينار|ر\.س)', r'(?:ريال|جنيه|درهم|دينار)\s*\d[\d.,]{2,}',
         r'\$\s?\d', r'€\s?\d', r'السعر\s*:\s*\d', r'\bسعر\s*:\s*\d']
COURT = [r'محاكم', r'المحاكم', r'الاختصاص القضائي', r'يُفسر هذا', r'يفسر هذا']
NEUTRAL = 'القانون الواجب التطبيق في دولة'


def v(out, slug, rule, detail):
    out.append({'target': slug, 'rule': rule, 'detail': detail})


# ---------------------------- docx ----------------------------
def check_docx(root, slug, out):
    path = os.path.join(root, 'files', slug + '.docx')
    try:
        z = zipfile.ZipFile(path)
    except Exception as e:
        v(out, slug, 'أ', 'مش قادر أفتح الملف: %s' % e); return
    doc = z.read('word/document.xml').decode('utf8')
    rels = z.read('word/_rels/document.xml.rels').decode('utf8')
    rmap = dict(re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', rels))

    def part_text(name):
        try:
            return ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', z.read('word/' + name).decode('utf8')))
        except KeyError:
            return ''

    secs = re.findall(r'<w:sectPr[^>]*>.*?</w:sectPr>', doc, re.S)
    refs = [re.findall(r'<w:(headerReference|footerReference)[^>]*r:id="([^"]+)"', s) for s in secs]

    # أ: الهيدر والفوتر والمراجع
    for i, rl in enumerate(refs):
        for kind, rid in rl:
            tgt = rmap.get(rid, '')
            if not tgt:
                v(out, slug, 'أ', 'مرجع %s مش موجود' % kind); continue
            t = part_text(tgt.lstrip('/'))
            if kind == 'headerReference' and t.strip():
                v(out, slug, 'أ', 'هيدر فيه نص: %r' % t.strip()[:40])
            if kind == 'footerReference' and i == len(refs) - 1:
                ftxt = z.read('word/' + tgt.lstrip('/')).decode('utf8')
                if 'PAGE' not in ftxt or 'NUMPAGES' not in ftxt:
                    v(out, slug, 'أ', 'الفوتر مفيهوش حقلي PAGE و NUMPAGES')
    allxml = b''.join(z.read(n) for n in z.namelist() if n.endswith('.xml') and n.startswith('word/'))

    # ب
    body_txt = ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', doc))
    for w in LIC:
        if w in body_txt:
            v(out, slug, 'ب', 'جوّه الملف: %r' % w)

    # د
    exts = [(round(int(a) / 36000), round(int(b) / 36000)) for a, b in
            re.findall(r'<wp:extent cx="(\d+)" cy="(\d+)"', doc)]
    full = [e for e in exts if e[1] >= 250]
    if len(full) != 1:
        v(out, slug, 'د', 'عدد صور الغلاف الكاملة = %d' % len(full))
    if len(secs) < 2:
        v(out, slug, 'د', 'مفيش قسم غلاف منفصل (sectPr=%d)' % len(secs))
    else:
        for kind, rid in refs[0]:
            tgt = rmap.get(rid, '')
            if tgt and part_text(tgt.lstrip('/')).strip():
                v(out, slug, 'د', 'قسم الغلاف فيه %s بنص' % kind)
    # عنوان مكرر بعد الغلاف
    first = None
    m = re.search(r'<w:sectPr', doc)
    if m:
        tail = doc[m.end():]
        for pm in re.finditer(r'<w:p\b.*?</w:p>', tail, re.S):
            t = ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', pm.group(0))).strip()
            if t:
                first = t; break
    page_h1 = page_title(root, slug)
    if first and page_h1 and norm(first) == norm(page_h1):
        v(out, slug, 'د', 'سطر عنوان مكرر بعد الغلاف: %r' % first[:40])

    # هـ: آخر عنصر في الملف (فقرة أو جدول) لازم يكون التوقيعات
    blocks = re.findall(r'<w:tbl>.*?</w:tbl>|<w:p\b.*?</w:p>', doc, re.S)
    last_txt = ''
    for b in reversed(blocks):
        t = ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', b)).strip()
        if t:
            last_txt = t; break
    if last_txt and 'التوقيع' not in last_txt and 'توقيع' not in last_txt:
        v(out, slug, 'هـ', 'آخر عنصر في الملف مش توقيعات: %r' % last_txt[:40])
    heads = re.findall(r'<w:t[^>]*>([' + AR + r']+)\.\s', body_txt)
    # و: ترقيم
    try:
        nums = [arnum2int(h) for h in heads]
        if nums and nums != list(range(1, len(nums) + 1)):
            v(out, slug, 'و', 'ترقيم الأقسام: %s' % nums[:12])
    except Exception:
        pass

    # ن + س + ع (على نص الملف)
    is_contract = page_kind(root, slug) == 'contract'
    for pat in ([] if slug in REGULATORY_STANDARD else COURT):
        if re.search(pat, body_txt):
            v(out, slug, 'ن', 'بند محاكم/تفسير في %s: %r' % ('عقد' if is_contract else 'نموذج', pat))
    if 'القانون المصري' in body_txt:
        v(out, slug, 'س', 'الملف فيه «القانون المصري»')
    if is_contract and 'القانون المعمول به' in body_txt and NEUTRAL not in body_txt:
        v(out, slug, 'ن', 'عقد فيه «القانون المعمول به» مش الصيغة المحايدة')
    for w in FILLER:
        if w in body_txt:
            v(out, slug, 'ع', 'حشو في الملف: %r' % w)
    items = re.findall(r'<w:t[^>]*>([' + AR + r']+-[' + AR + r']+)\s([^<]*)</w:t>', body_txt)
    seen = {}
    for num, txt in items:
        t = re.sub(r'\s+', ' ', txt).strip()
        if len(t) > 40:
            if t in seen:
                v(out, slug, 'ع', 'بند مكرر حرفيًا: %s = %s' % (seen[t], num))
            else:
                seen[t] = num
    defined = re.search(r'الطرف الأول\s*[:：]', body_txt) and re.search(r'الطرف الثاني\s*[:：]', body_txt)
    if not is_contract and not defined and re.search(r'الطرف الثاني', body_txt):
        v(out, slug, 'ع', 'نموذج فيه إشارة لـ«الطرف الثاني»')


# ---------------------------- pages ----------------------------
def page_files(root):
    for f in sorted(glob.glob(os.path.join(root, '*.html'))):
        b = os.path.basename(f)
        if b in SKIP_PAGES:
            continue
        yield b[:-5], f


def page_title(root, slug):
    p = os.path.join(root, slug + '.html')
    if not os.path.exists(p):
        return ''
    h = open(p, encoding='utf-8').read()
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    return re.sub('<[^>]+>', '', m.group(1)).strip() if m else ''


def page_kind(root, slug):
    p = os.path.join(root, slug + '.html')
    if not os.path.exists(p):
        return '?'
    h = open(p, encoding='utf-8').read()
    if 'k-contract' in h:
        return 'contract'
    if 'k-form' in h:
        return 'form'
    return '?'


def norm(t):
    return re.sub(r'\s+', ' ', re.sub(r'^نموذج\s+', '', (t or '').strip()))


def check_page(root, slug, path, out):
    h = open(path, encoding='utf-8').read()
    is_tpl = ('/files/%s.docx' % slug) in h
    SUBS = ('المرفقات', 'التوقيعات', 'الختم والتوقيع', 'الاعتماد والتوقيع', 'المرفقات والتوقيع')
    span0 = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', h)
    ft = ''
    if span0:
        i0 = span0.end(); d0 = 1; j0 = i0
        for m0 in re.finditer(r'<div\b|</div>', h[i0:]):
            d0 += -1 if m0.group(0) == '</div>' else 1
            if d0 == 0:
                j0 = i0 + m0.start(); break
        ft = h[i0:j0]
    allh3 = [re.sub('<[^>]+>', '', x).strip() for x in re.findall(r'<h3[^>]*>(.*?)</h3>', ft, re.S)]
    heads = [x for x in allh3 if re.match(r'^[' + AR + r']+\.', x) or x.startswith('البند ')]
    subs = [x for x in allh3 if x not in heads and (x.strip() in SUBS or x.startswith('التمهيد')
            or x.startswith('الملحق') or x.startswith('إقرار الاطلاع'))]
    if not heads:
        heads = [re.sub('<[^>]+>', '', x).strip() for x in
                 re.findall(r'<h3[^>]*id="clause-\d+"[^>]*>(.*?)</h3>', ft, re.S)]
    ul = re.search(r'<ul class="clauses">(.*?)</ul>', h, re.S)
    nli = len(re.findall(r'<li\b', ul.group(1))) if ul else 0

    # ز
    for m in (re.finditer(r'يتضمن النموذج\s+([^:،<]{2,25}?)\s+(بندًا|بنود)\s*:', h) if (is_tpl and heads) else []):
        word = m.group(1).strip()
        n = WORDS.get(word)
        if n is None:
            v(out, slug, 'ز', 'عدد غير معروف بالحروف: %r' % word)
        elif n != len(heads):
            v(out, slug, 'ز', 'العدّاد %r=%d والأقسام %d' % (word, n, len(heads)))
    if is_tpl and heads and (len(heads) + len(subs)) != nli:
        v(out, slug, 'ز', 'الفهرس %d عنصر والأقسام %d (+%d عناوين فرعية)' % (nli, len(heads), len(subs)))

    # ت: التوقيعات مش قسم مرقّم
    if is_tpl:
        for x in allh3:
            bare = re.sub(r'^[' + AR + r'0-9]+\.\s*', '', x).strip()
            if bare.startswith('التوقيعات') and bare != x:
                v(out, slug, 'ت', 'قسم التوقيعات مرقّم: %r' % x[:40])
                break

    # ح
    for a, b in (zip(heads, heads[1:]) if is_tpl else []):
        if a and a == b:
            v(out, slug, 'ح', 'عنوان مكرر متتالي: %r' % a[:40])

    # ط
    lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
    types = ' '.join(lds)
    for t in (('Product', 'FAQPage', 'BreadcrumbList') if is_tpl else ()):
        if t not in types:
            v(out, slug, 'ط', 'JSON-LD ناقص %s' % t)
    if is_tpl and ('"offers"' in types or '"price"' in types):
        v(out, slug, 'ط', 'JSON-LD فيه offers/price')

    # ي
    can = re.search(r'<link rel="canonical" href="([^"]+)"', h)
    want = '%s/%s.html' % (SITE, slug)
    if not can:
        v(out, slug, 'ي', 'مفيش canonical')
    elif can.group(1).rstrip('/') not in (want, want.replace('https://', 'http://')):
        if 'مش منشور' not in h:
            v(out, slug, 'ي', 'canonical غلط: %s' % can.group(1))
    for href in set(re.findall(r'href="([^"]+)"', h)):
        if href.startswith(('http', 'mailto:', 'tel:', '#', '//', 'javascript:')):
            continue
        tgt = href.split('#')[0].split('?')[0]
        if not tgt or not tgt.endswith(('.html', '/')):
            continue
        if tgt.startswith('/'):
            fp = os.path.join(root, tgt.lstrip('/'))
            if tgt.endswith('/'):
                fp = os.path.join(fp, 'index.html')
        else:
            fp = os.path.join(os.path.dirname(path), tgt)
        if not os.path.exists(fp):
            v(out, slug, 'ي', 'لينك داخلي مش موجود: %s' % href)
    for src in set(re.findall(r'(?:src|content)="([^"]+\.(?:png|jpe?g|webp|svg))"', h)):
        if src.startswith('http'):
            continue
        fp = os.path.join(root, src.lstrip('/'))
        if not os.path.exists(fp):
            v(out, slug, 'ي', 'صورة مش موجودة: %s' % src)

    # ك — صفحات alias (noindex) مستثناة من قاعدة زر واتساب/السعر
    if 'noindex' not in h.lower():
        text = re.sub(r'<script.*?</script>', ' ', h, flags=re.S)
        text = re.sub(r'<style.*?</style>', ' ', text, flags=re.S)
        text = re.sub(r'<[^>]+>', ' ', text)
        if re.search(r'(?:\+?20|0)\s?1[0125]\d[\s\-]?\d{3,4}[\s\-]?\d{3,4}', text):
            v(out, slug, 'ك', 'رقم تليفون كنص')
        for pat in PRICE:
            if re.search(pat, text):
                v(out, slug, 'ك', 'سعر مكتوب: %r' % pat)
        if 'wa.me' not in h:
            v(out, slug, 'ك', 'مفيش زر واتساب')

    # ل
    span = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', h) if is_tpl else None
    if span:
        i = span.end(); depth = 1; j = i
        for m2 in re.finditer(r'<div\b|</div>', h[i:]):
            depth += -1 if m2.group(0) == '</div>' else 1
            if depth == 0:
                j = i + m2.start(); break
        block = h[i:j] if j > i else ''
        for w in MARKETING:
            if w in block:
                v(out, slug, 'ل', 'عبارة تسويقية في بلوك النص: %r' % w)

    # م
    dp = os.path.join(root, 'files', slug + '.docx')
    if re.fullmatch(r'google[0-9a-f]+', slug):
        return
    if is_tpl and os.path.exists(dp):
        sha = hashlib.sha256(open(dp, 'rb').read()).hexdigest()[:8]
        hs = re.findall(r'/files/%s\.docx\?v=([0-9a-f]+)' % re.escape(slug), h)
        if not hs:
            v(out, slug, 'م', 'مفيش لينك تحميل بالهاش')
        else:
            for x in set(hs):
                if x != sha:
                    v(out, slug, 'م', '?v=%s والهاش %s' % (x, sha))

    # ن + س على الصفحة
    if 'noindex' in h.lower():
        return
    kind = page_kind(root, slug)
    for pat in ([] if slug in REGULATORY_STANDARD else COURT):
        if re.search(pat, h):
            v(out, slug, 'ن', 'الصفحة فيها %r (%s)' % (pat, kind))
    if 'القانون المصري' in h:
        v(out, slug, 'س', 'الصفحة فيها «القانون المصري»')


# ------------------------ المرحلة ٢: فحص العرض ------------------------
import subprocess, random, tempfile, shutil, zipfile

RTL = dict.fromkeys(map(ord, '\u202a\u202b\u202c\u202d\u202e\u200e\u200f\u2066\u2067\u2068\u2069'), None)

def _clean(t):
    return t.translate(RTL)

def _has(t, w):
    """pdftotext بيرجّع العربي بترتيب بصري معكوس ساعات — نجرّب الاتجاهين."""
    t = _clean(t)
    return w in t or w[::-1] in t

def _headings(docx):
    try:
        x = zipfile.ZipFile(docx).read('word/document.xml').decode('utf-8', 'ignore')
    except Exception:
        return set()
    out = set()
    for m in re.finditer(r'<w:p\b.*?</w:p>', x, re.S):
        p = m.group(0)
        if not re.search(r'w:pStyle w:val="Heading[123]"', p):
            continue
        t = _clean(''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p))).strip()
        if len(t) > 6:
            out.add(t)
    return out

def _pdf_pages(pdf):
    out = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
    m = re.search(r'Pages:\s+(\d+)', out)
    return int(m.group(1)) if m else 0

def _page_text(pdf, i):
    return _clean(subprocess.run(['pdftotext', '-f', str(i), '-l', str(i), pdf, '-'],
                                 capture_output=True, text=True).stdout)

def _page_boxes(pdf, i):
    x = subprocess.run(['pdftotext', '-bbox', '-f', str(i), '-l', str(i), pdf, '-'],
                       capture_output=True, text=True).stdout
    pw = re.search(r'width="([\d.]+)" height="([\d.]+)"', x)
    words = [(float(a), float(b), float(c), float(d), _clean(w)) for a, b, c, d, w in
             re.findall(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)<', x)]
    return (float(pw.group(1)), float(pw.group(2))) if pw else (595.0, 842.0), words

def render_check(root, slug, out, workdir):
    src = os.path.join(root, 'files', slug + '.docx')
    pdf = os.path.join(workdir, slug + '.pdf')
    if not os.path.exists(pdf):
        subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', workdir, src],
                       capture_output=True, timeout=180)
        if not os.path.exists(pdf):
            v(out, slug, 'عرض', 'فشل التحويل لـPDF'); return
    n = _pdf_pages(pdf)
    if n == 0:
        v(out, slug, 'عرض', 'PDF مفيهوش صفحات'); return
    heads = _headings(src)
    t1 = _page_text(pdf, 1).strip()
    if t1:
        v(out, slug, 'عرض', 'نص على صفحة الغلاف: %r' % t1[:40])
    for i in range(1, n + 1):
        (pw, ph), words = _page_boxes(pdf, i)
        if i > 1:
            band = [w for x0, y0, x1, y1, w in words if y0 > ph - 55]
            nums = [w for w in band if re.fullmatch(r'[\d٠-٩]+', w)]
            rev = [w[::-1] for w in band]
            if not nums:
                v(out, slug, 'عرض', 'مفيش رقم فوتر على صفحة %d' % i)
            elif not ('صفحة' in rev and 'من' in rev):
                v(out, slug, 'عرض', 'فوتر صفحة %d مش «صفحة X من Y»: %r' % (i, ' '.join(band)[:40]))
            else:
                def _num(x):
                    try:
                        return arnum2int(x)
                    except Exception:
                        return int(x) if re.fullmatch(r'[0-9]+', x) else -1
                got = [_num(x) for x in nums[:2]]
                if i not in got:
                    v(out, slug, 'عرض', 'فوتر صفحة %d مكتوب %r (المتوقع %d من %d)' % (i, nums[:2], i, n))
                if n not in got:
                    v(out, slug, 'عرض', '«من» غلط في صفحة %d: %r (المجموع %d)' % (i, nums[:2], n))
            top = [w for x0, y0, x1, y1, w in words if y0 < 42]
            if any('محامي' in w or 'محامي' in w[::-1] for w in top):
                v(out, slug, 'عرض', 'هيدر ظاهر على صفحة %d: %r' % (i, ' '.join(top)[:40]))
        for x0, y0, x1, y1, w in words:
            if y0 > ph - 55:
                continue
            if x0 < 6 or x1 > pw - 6 or y0 < 6 or y1 > ph - 6:
                v(out, slug, 'عرض', 'نص خارج حدود الصفحة %d: %r' % (i, w[:20])); break
        if heads:
            lines = [l.strip() for l in _page_text(pdf, i).splitlines() if l.strip()]
            for a, b in zip(lines, lines[1:]):
                if a == b and (a in heads or a[::-1] in heads):
                    v(out, slug, 'عرض', 'عنوان مكرر متتالي (صفحة %d): %r' % (i, a[:40])); break
    last = _page_text(pdf, n)
    if not _has(last, 'التوقيع'):
        v(out, slug, 'عرض', 'آخر صفحة مفيهاش توقيعات')
    else:
        pos = max(last.rfind('التوقيع'), last.rfind('عيقوتلا'))
        if re.search(r'[\d٠-٩]+-[\d٠-٩]+', last[pos:]):
            v(out, slug, 'عرض', 'فيه بند مرقّم بعد التوقيعات في آخر صفحة')

def render_phase(root, out, full=False, sample=40, seed=1234):
    slugs = [os.path.basename(f)[:-5] for f in sorted(glob.glob(os.path.join(root, 'files', '*.docx')))]
    if not full:
        random.seed(seed)
        slugs = random.sample(slugs, min(sample, len(slugs)))
    wd = tempfile.mkdtemp(prefix='chk-render-')
    try:
        for k in range(0, len(slugs), 40):
            chunk = slugs[k:k + 40]
            subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', wd] +
                           [os.path.join(root, 'files', s + '.docx') for s in chunk],
                           capture_output=True, timeout=900)
            for s in chunk:
                try:
                    render_check(root, s, out, wd)
                except Exception as e:
                    v(out, s, 'عرض', 'خطأ في فحص العرض: %s' % e)
    finally:
        shutil.rmtree(wd, ignore_errors=True)


def main():
    root = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
    out = []
    pages = list(page_files(root))
    docx = [os.path.basename(f)[:-5] for f in sorted(glob.glob(os.path.join(root, 'files', '*.docx')))]
    for slug, path in pages:
        try:
            check_page(root, slug, path, out)
        except Exception as e:
            v(out, slug, '?', 'خطأ في الفحص: %s' % e)
    for slug in docx:
        try:
            check_docx(root, slug, out)
        except Exception as e:
            v(out, slug, '?', 'خطأ في الفحص: %s' % e)
    if '--no-render' not in sys.argv:
        render_phase(root, out, full=('--full' in sys.argv))
    seen = set(); uniq = []
    for o in out:
        k = (o['target'], o['rule'], o['detail'])
        if k in seen: continue
        seen.add(k); uniq.append(o)
    out = uniq
    bp = os.path.join(root, 'tools', 'baseline.json')
    if '--update-baseline' in sys.argv:
        json.dump(sorted([[o['target'], o['rule'], o['detail']] for o in out], key=str),
                  open(bp, 'w'), ensure_ascii=False, indent=1)
        print('baseline updated: %d' % len(out))
        return 0
    known = set()
    if os.path.exists(bp):
        try:
            known = {tuple(x) for x in json.load(open(bp))}
        except Exception:
            known = set()
    new = [o for o in out if (o['target'], o['rule'], o['detail']) not in known]
    if '--json' in sys.argv:
        j = sys.argv[sys.argv.index('--json') + 1]
        json.dump(out, open(j, 'w'), ensure_ascii=False, indent=1)
    from collections import Counter
    by_rule = Counter(o['rule'] for o in out)
    print('صفحات: %d | ملفات docx: %d | مخالفات: %d (معروفة في الـbaseline: %d | جديدة: %d)'
          % (len(pages), len(docx), len(out), len(out) - len(new), len(new)))
    for r in sorted(by_rule):
        print('  %-3s %-55s %d' % (r, RULES.get(r, '?'), by_rule[r]))
    print('\nأول 20 مخالفة جديدة:')
    for o in (new or out)[:20]:
        print('  %-32s %s  %s' % (o['target'], o['rule'], o['detail'][:90]))
    return 1 if new else 0


if __name__ == '__main__':
    sys.exit(main())
