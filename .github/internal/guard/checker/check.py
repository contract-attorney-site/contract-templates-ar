#!/usr/bin/env python3
"""فاحص arabiccontracts.com — قواعد تمنع تكرار أخطاء النماذج.
الاستخدام:
  python3 check.py --dir /path/to/checkout      # على شيك أوت قبل الدفع
  python3 check.py --urls urls.txt              # على لينكات لايف (سطر لكل رابط)
  python3 check.py --dir . --csv out.csv --json out.json
بيمرجّع exit 1 لو فيه خطأ مستوى ERROR.
"""
import argparse, os, re, sys, json, csv, urllib.request, html

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'catalog-index.json')
def load_products():
    """مجموعة الـslug بتاعة صفحات المنتج من catalog-index.json (١١٣٦)."""
    try:
        if not os.path.exists(CACHE):
            r = urllib.request.urlopen(urllib.request.Request('https://arabiccontracts.com/catalog-index.json', headers={'User-Agent':'Mozilla/5.0'}), timeout=30)
            open(CACHE,'wb').write(r.read())
        idx = json.load(open(CACHE, encoding='utf-8'))
        return {i[0] for i in idx}
    except Exception:
        return set()
PRODUCTS = load_products()

# ---------- صفحات مش محتوى: قوالب بناء وملفات تحقق — تتخطى ----------
SKIP_PREFIXES = ('templates/',)
STUB_MAX_BYTES = 1024

def is_nonpage(rel):
    """ملف مش صفحة موقع: قالب بناء أو ملف تحقق Search Console."""
    if rel.endswith('.html') and rel.startswith(SKIP_PREFIXES):
        return True
    if rel.endswith('.html') and os.path.basename(rel).startswith('google'):
        return True
    return False

def _canon(h):
    can = re.findall(r'rel="canonical"[^>]*href="([^"]+)"', h) or re.findall(r'href="([^"]+)"[^>]*rel="canonical"', h)
    return can[0] if can else None

def is_redirect_stub(h, rel):
    """صفحة تحويل مش صفحة محتوى: meta refresh، أو أقل من ١ كيلو، أو canonical على مسار تانى ونصها أقل من ٦٠ كلمة."""
    if len(h.encode('utf-8', 'replace')) < STUB_MAX_BYTES:
        return True
    if re.search(r'http-equiv=["\']refresh', h, re.I):
        return True
    can = _canon(h)
    if can:
        own = re.sub(r'^https?://[^/]+/', '', rel).lstrip('/')
        c = re.sub(r'^https?://[^/]+/', '', can).lstrip('/')
        if own and c and c != own and len(text_of(h).split()) < 60:
            return True
    return False

# ---------- قواعد ----------
ARTICLE_IN_BODY = re.compile(r'الماد[ةه]\s*[\(\[]?\s*(\d{1,3})')
ARTICLE_ALLOWED = {
    # 53 = نظام العمل السعودي (ذكر مشروع) · 23–25 = القانون المدني المصري
    '53', '23', '24', '25',
    # قانون العمل المصري ١٤ لسنة ٢٠٢٥ — أرقام متحقَّقة من النص الرسمي (الجريدة الرسمية، العدد ١٨ تابع، ٣ مايو ٢٠٢٥)
    # --- إضافات متحقَّقة حرفيًا من النص الرسمي: قانون العمل ١٤ لسنة ٢٠٢٥ (الجريدة الرسمية، العدد ١٨ تابع، ٣ مايو ٢٠٢٥) ---
    # ١١٠: "يُحظر على صاحب العمل أن ينقل العامل من فئة عمال الأجر الشهرى إلى فئة عمال اليومية، أو بالأجر الأسبوعى، أو بالساعة، أو بالإنتاج، إلا بعد موافقته"
    # ١١٥: "لا تبرأ ذمة صاحب العمل من الأجر إلا إذا وقع العامل بما يفيد استلام الأجر فى السجل المعد لذلك، أو فى كشوف الأجور، أو إتمام تحويل أجره ومستحقاته إلى حسابه بأحد البنوك"
    # ١٣٧: "على كل صاحب عمل يستخدم عشرة عمال فأكثر أن يُعد لائحة بقواعد تنظيم العمل ... على أن تتضمن على الأخص نظم الترقى، والنقل، والأجور"
    # ١٥٠: "إذا لم تتم تسوية النزاع وديًا يحرر رئيس اللجنة محضرًا بما تم، ويوقع منه ومن طرفى النزاع، ويثبت ما تم من أعمال وما تلقته اللجنة من مستندات"
    '110', '115', '137', '150',
    '12', '54', '55', '56', '89', '92', '107', '118', '119', '122', '141', '145', '146', '147',
    '242', '246', '253', '254', '259', '260',
    # القانون المدني ١٣١ لسنة ١٩٤٨ — أرقام متحقَّقة من النص الرسمي (الوقائع المصرية، العدد ١٠٨ مكرر، ٢٩ يوليو ١٩٤٨)
    '148', '303', '305', '307', '341', '362', '447', '457', '538', '539', '542', '543', '544',
    '558', '563', '564', '565', '571', '580', '585', '586', '635', '636', '640', '641', '646',
    '649', '651',
    # القانون المدني — البيع وحق الانتفاع (المواد ٤١٨، ٩٨٥–٩٩٣)
    '418', '985', '986', '987', '988', '989', '990', '991', '993',
    # قانون التجارة ١٧ لسنة ١٩٩٩ — الشيك (المواد ٤٧٢–٤٧٤)
    '472', '473', '474',
}
AR_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')


def norm_digits(x):
    return x.translate(AR_DIGITS)
# ملاحظة: نقاط التعبئة (..... / ..../..../....م) دى **صح** فى عقود عربية، مش عيب.
# فمفيش قاعدة عليها. الفراغ الحقيقى = قالب لم يُملأ.
PLACEHOLDER = [
    (r'\[[^\]]{0,40}\]', 'brackets'),
    # mustache = قوسين مزدوجين {{…}} — قوس واحد {} هو كود JS عادى (push({}) فى سكربت أدسنس)
    (r'\{\{[^}]{0,40}\}\}', 'mustache'),
    (r'كذا\s+كذا', 'kadha'),
    (r'ضع\s+هنا', 'put-here'),
    (r'اكتب\s+هنا', 'write-here'),
    (r'\bXXX+\b', 'xxx'),
    (r'\bTBD\b', 'tbd'),
    (r'\bLorem\s+ipsum\b', 'lorem'),
]
CURRENCY = [('SAR', re.compile(r'ريال|ر\.\s?س(?![أ-ي])|SAR\b')), ('EGP', re.compile(r'جنيه|ج\.\s?م(?![أ-ي])|EGP\b'))]
SAUDI_LAW = re.compile(r'نظام\s+المعاملات\s+المدنية|هيئة\s+العقار|المرسوم\s+الملكي|م\/\s?١٩١')

def text_of(h):
    h = re.sub(r'<(script|style|nav|footer|header)[^>]*>.*?</\1>', ' ', h, flags=re.S|re.I)
    m = re.search(r'<main[^>]*>(.*?)</main>', h, re.S|re.I)
    body = m.group(1) if m else h
    body = re.sub(r'<[^>]+>', ' ', body)
    return re.sub(r'[ \t\u00a0]+', ' ', html.unescape(body))

# حارس المصدر: صفحة منقولة حرفيًا. لازم دقيق — «هوامش الربح» مش بلوك حواشى،
# و«دون اختصار أو تغيير» مش تعهد نقل.
GUARD_PATTERNS = [
    (r'هوامش', 'بلوك حواشى'),
    (r'الحواشى', 'بلوك حواشى'),
    (r'دون\s+اختصار[^.]{0,30}(?:إعادة|صياغة|كما\s+ورد|نقل)', 'تعهد نقل حرفى'),
    (r'(?:منقول|نُقل|نقل)\s+(?:حرفيًا|حرفيا|دون\s+تصرف)', 'تعهد نقل حرفى'),
]
FOOTNOTE_MARK = re.compile(r'\(\s*[٠-٩0-9]{1,3}\s*\)')
def source_guard(t):
    tags = []
    has_fn = len(FOOTNOTE_MARK.findall(t)) >= 3
    for pat, tag in GUARD_PATTERNS:
        if re.search(pat, t):
            if tag == 'بلوك حواشى' and not has_fn:
                continue
            if tag not in tags:
                tags.append(tag)
    return tags

def get(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30)
    return r.status, r.read().decode('utf-8', 'replace')

def checks(url, h, kind=None):
    out = []
    def add(level, code, msg):
        out.append({'level': level, 'code': code, 'msg': msg, 'url': url})
    if not h.strip():
        add('ERROR', 'EMPTY_FILE', 'ملف فاضي')
        return out
    t = text_of(h)
    words = len(t.split())
    guard = source_guard(t)
    TEXT_RULES = True
    if guard:
        add('INFO', 'SOURCE_GUARD', 'صفحة منقولة حرفيًا (%s) — قواعد النص متوقفة' % ' · '.join(guard))
        TEXT_RULES = False
    # المنتج = مسار الصفحة نفسه، مش اسمها الأساسى:
    # explained/manpower-recruitment.html مش المنتج manpower-recruitment
    _p = re.sub(r'^https?://[^/]+/', '', url.split('?')[0]).strip('/')
    _p = re.sub(r'(^|/)index\.html?$', '', _p)
    slug = re.sub(r'\.html?$', '', _p)
    is_product = ('/' not in slug) and slug in PRODUCTS
    # ١) نص العقد
    if is_product and words < 150:
        add('ERROR', 'THIN_CONTRACT', 'صفحة منتج بنص %d كلمة بس' % words)
    if not re.search(r'<h1', h, re.I):
        add('ERROR', 'NO_H1', 'مفيش <h1>')
    # ٢) فراغات (بتتوقف لو الصفحة منقولة حرفيًا)
    t_ph = re.sub(r'(ملحق|Annex)\s*\[[٠-٩0-9]{1,3}\]', r'\1', t) if TEXT_RULES else t
    for pat, name in (PLACEHOLDER if TEXT_RULES else []):
        hits = re.findall(pat, t_ph)
        if name == 'brackets':
            def _fillin(body):
                # فراغ تعبئة: نقط/شرطات/فراغات، أو كلمة إنجليزية قصيرة، أو وصف عربي، أو محدّد CSS
                if re.fullmatch(r'[.\s/\-]*|[A-Za-z][A-Za-z /\-]{0,39}', body): return True
                if re.fullmatch(r'[.\s/\-\u0600-\u06FF0-9:،؛()«»"\']*', body): return True
                if re.search(r'[="\'\^]', body): return True
                return False
            hard = [x for x in hits if not _fillin(x[1:-1])]
            soft = len(hits) - len(hard)
            if soft:
                add('WARN', 'BLANK_BRACKETS_CHOICE', '%d قوس اختيار/نقاط (مش فراغ)' % soft)
            hits = hard
        n = len(hits)
        if n:
            add('ERROR' if name in ('brackets', 'mustache', 'kadha', 'put-here', 'write-here', 'lorem') else 'WARN', 'BLANK_' + name.upper(), '%d موضع فراغ (%s)' % (n, name))
    # ٣) أرقام مواد جوه المتن
    if is_product and TEXT_RULES:
        nums = {norm_digits(m.group(1)) for m in ARTICLE_IN_BODY.finditer(t)}
        bad = {n for n in nums if n not in ARTICLE_ALLOWED}
        if bad:
            add('ERROR', 'ARTICLE_NO_IN_BODY', 'أرقام مواد فى المتن: ' + ','.join(sorted(bad)))
    # ٤) عملة/نظام
    for tag, rx in CURRENCY:
        c = len(rx.findall(t))
        if c:
            add('WARN', 'CURRENCY_' + tag, '%d ذكر لعملة %s' % (c, tag))
    if SAUDI_LAW.search(t):
        add('WARN', 'SAUDI_LAW_MENTION', 'ذكر لنظام سعودى فى المتن')
    # ٤.٤) لينك مقلوب: الستايل فى النص والنص فى الستايل (عيب related-contracts)
    for am in re.finditer(r'<a\s([^>]*?)>([^<]*)</a>', h):
        attrs, txt = am.group(1), am.group(2)
        sm = re.search(r'style="([^"]*)"', attrs)
        sv = sm.group(1) if sm else None
        bad = False
        if '!important' in txt or 'style=' in txt or re.search(r'#[0-9a-fA-F]{6}', txt):
            bad = True
        elif sv is not None and sv.strip() and ':' not in sv:
            bad = True
        if bad:
            add('ERROR', 'ANCHOR_TEXT_IS_CSS', 'لينك نصه ستايل: ' + (txt[:40] or sv or '')[:40])
            break
    # ٤.٥) توكنات قوالب مش مستبدلة (?v=__MM__ وأخواتها) — عيب كاش بستنج + سكربتات ناقصة
    ph = sorted(set(re.findall(r'\?v=(__[A-Za-z0-9_]+__)', h)))
    if ph:
        add('ERROR', 'UNFILLED_ASSET_TOKEN', 'توكنات ?v= مش مستبدلة: ' + ','.join(ph))
    # ٥) ملفات التحميل
    if is_product:
        if not re.search(r'/files/%s\.docx' % re.escape(slug), h):
            add('ERROR', 'NO_DOCX', 'مفيش /files/%s.docx' % slug)
        if not re.search(r'/files/%s\.pdf' % re.escape(slug), h):
            add('WARN', 'NO_PDF', 'مفيش /files/%s.pdf' % slug)
    # ٦) ميتاداتا
    titles = re.findall(r'<title[^>]*>(.*?)</title>', h, re.S|re.I)
    if not titles:
        add('ERROR', 'NO_TITLE', 'مفيش <title>')
    elif len(titles[0].strip()) > 75:
        add('WARN', 'LONG_TITLE', 'العنوان %d حرف' % len(titles[0].strip()))
    can = re.findall(r'rel="canonical"[^>]*href="([^"]+)"', h) or re.findall(r'href="([^"]+)"[^>]*rel="canonical"', h)
    if not can:
        add('WARN', 'NO_CANONICAL', 'مفيش canonical')
    elif url.startswith('http'):
        base = re.sub(r'^https?://[^/]+', '', url.split('?')[0]).lstrip('/')
        cpath = can[0].replace('https://arabiccontracts.com/', '').lstrip('/')
        if base and cpath and base != cpath:
            add('INFO', 'CROSS_CANONICAL', 'canonical → ' + cpath)
    # ٧) لينكات
    if re.search(r'href="[^"]*\?[^"]*[^\x00-\x7f]', h):
        add('ERROR', 'UNENCODED_CAT', 'رابط فيه حروف غير ASCII غير مُرمَّزة')
    if re.search(r'href="(?:https?://arabiccontracts\.com)?/index\.html"', h):
        add('WARN', 'LINK_TO_INDEX_HTML', 'لينك لـ /index.html')
    # ٨) صفحة فاضية لازم noindex
    if words < 60 and 'noindex' not in h:
        add('WARN', 'THIN_NO_NOINDEX', 'نص %d كلمة بدون noindex' % words)
    return out


# ---------- لينك تحميل بـ?v= لازم يساوى هاش الملف ----------
DL = re.compile(r'href="(?:[^"]*?/)?((?:en/)?files/[^"?]+)\?v=([0-9a-f]{8})"')

def dl_hash_checks(root):
    """كل لينك تحميل ?v=<sha8> لازم يطابق sha256[:8] للملف على الديسك."""
    import hashlib
    cache = {}
    rows = []
    for r, _, fs in os.walk(root):
        if '/.git' in r: continue
        for f in fs:
            p = os.path.join(r, f)
            try:
                cache[os.path.relpath(p, root).replace(os.sep, '/')] = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:8]
            except Exception:
                pass
    seen = set()
    for r, _, fs in os.walk(root):
        if '/.git' in r: continue
        for f in fs:
            if not f.endswith('.html'): continue
            p = os.path.join(r, f)
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            try:
                h = open(p, encoding='utf-8', errors='replace').read()
            except Exception:
                continue
            for m in DL.finditer(h):
                name, v = m.group(1), m.group(2)
                # hrefs are often page-relative (files/x.pdf inside books/coloring/):
                # resolve against the page's own directory first, then the repo root
                if name not in cache:
                    rel_dir = os.path.dirname(rel)
                    cand = os.path.normpath(os.path.join(rel_dir, name)).replace(os.sep, '/')
                    if cand in cache:
                        name = cand
                if name not in cache:
                    try:
                        from urllib.parse import unquote
                        name = unquote(name)
                    except Exception:
                        pass
                if name not in cache:
                    key = (rel, name)
                    if key not in seen:
                        seen.add(key)
                        rows.append({'level': 'WARN', 'code': 'DL_MISSING',
                                     'msg': '%s?v=%s — الملف مش موجود فى الريبو (اللينك هيرجّع 404)' % (name, v),
                                     'url': rel})
                    continue
                if cache[name] != v:
                    key = (rel, name)
                    if key in seen: continue
                    seen.add(key)
                    rows.append({'level': 'ERROR', 'code': 'DL_STALE_V',
                                 'msg': '%s?v=%s (الملف %s)' % (name, v, cache[name]),
                                 'url': rel})
    return rows



# ---------- JSON-LD لازم يتحلل JSON صالح (ERROR) ----------
LD_BLOCK = re.compile(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', re.S)

def jsonld_checks(root):
    """كل بلوك application/ld+json لازم يعدى json.loads — كائنين ملزوقين = البلوك كله ضايع عند جوجل."""
    import json as _json
    rows = []
    for r, _, fs in os.walk(root):
        if '/.git' in r: continue
        for f in fs:
            if not f.endswith('.html'): continue
            p = os.path.join(r, f)
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            if is_nonpage(rel): continue
            try:
                h = open(p, encoding='utf-8', errors='replace').read()
            except Exception:
                continue
            if is_redirect_stub(h, rel): continue
            if 'application/ld+json' not in h: continue
            if re.search(r'http-equiv="refresh"', h) and 'noindex' in h: continue
            for i, b in enumerate(LD_BLOCK.findall(h), 1):
                try:
                    _json.loads(b.strip())
                except Exception as e:
                    rows.append({'level': 'ERROR', 'code': 'JSONLD_INVALID',
                                 'msg': 'بلوك %d: %s' % (i, str(e)[:60]), 'url': rel})
    return rows


# ---------- Product من غير offers (ERROR) + hreflang مش متبادل (WARN) ----------
def _html_pages(root):
    for r, _, fs in os.walk(root):
        if '/.git' in r: continue
        for f in fs:
            if not f.endswith('.html'): continue
            p = os.path.join(r, f)
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            if is_nonpage(rel): continue
            try:
                h = open(p, encoding='utf-8', errors='replace').read()
            except Exception:
                continue
            if is_redirect_stub(h, rel): continue
            if re.search(r'http-equiv="refresh"', h) and 'noindex' in h: continue
            yield rel, h


def _nodes(block):
    import json as _json
    try:
        o = _json.loads(block.strip())
    except Exception:
        return []
    return o if isinstance(o, list) else [o]


def product_offers_check(root):
    """Product من غير offers مش صالح عند جوجل — يا إما offers، يا إما نوع تانى."""
    rows = []
    for rel, h in _html_pages(root):
        if 'Product' not in h: continue
        for b in LD_BLOCK.findall(h):
            for x in _nodes(b):
                if isinstance(x, dict) and x.get('@type') == 'Product' and 'offers' not in x:
                    rows.append({'level': 'ERROR', 'code': 'PRODUCT_NO_OFFERS',
                                 'msg': 'Product من غير offers: %s' % str(x.get('name'))[:40], 'url': rel})
    return rows


HL = re.compile(r'<link\b[^>]*>', re.I)

def _hreflangs(h):
    out = {}
    for tag in HL.findall(h):
        if 'hreflang' not in tag: continue
        l = re.search(r'hreflang="([^"]+)"', tag); u = re.search(r'href="([^"]+)"', tag)
        if l and u: out.setdefault(l.group(1), u.group(1))
    return out

def _rel(u):
    u = re.sub(r'^https?://arabiccontracts\.com', '', u)
    u = u.lstrip('/')
    if u == '' or u.endswith('/'): u += 'index.html'
    return u

def hreflang_check(root):
    """hreflang لازم يكون متبادل: لو A بتقول B هى نسخة اللغة L، لازم B تقول A هى نسخة لغتها."""
    m = {}; langof = {}
    for rel, h in _html_pages(root):
        lm = re.search(r'<html[^>]*\blang="([^"]+)"', h)
        langof[rel] = (lm.group(1) if lm else '?')[:2]
        d = _hreflangs(h)
        if d: m[rel] = {k: _rel(v) for k, v in d.items()}
    rows = []
    for f, d in m.items():
        L = langof.get(f, '?')
        for lang, t in d.items():
            if lang == 'x-default' or t == f or lang == L: continue
            if not os.path.exists(os.path.join(root, t)):
                rows.append({'level': 'WARN', 'code': 'HREFLANG_NOT_RECIPROCAL',
                             'msg': '%s → %s (الملف مش موجود)' % (lang, t), 'url': f}); continue
            if m.get(t, {}).get(L) != f:
                rows.append({'level': 'WARN', 'code': 'HREFLANG_NOT_RECIPROCAL',
                             'msg': '%s → %s والرجوع بيشاور على %s' % (lang, t, m.get(t, {}).get(L)), 'url': f})
    return rows

# ---------- مصدر خارجى واحد بيحمل صفحات كتير = نقطة فشل واحدة (WARN) ----------
EXT_A = re.compile(r'<a\s[^>]*href="(https?://[^"]+)"', re.I)

def external_spof(root, limit=50):
    """أى href خارجى متكرر على limit صفحة أو أكتر → WARN (مش ERROR، مش بيوقف دفع)."""
    pages = {}
    for r, _, fs in os.walk(root):
        if '/.git' in r: continue
        for f in fs:
            if not f.endswith('.html'): continue
            p = os.path.join(r, f)
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            if is_nonpage(rel): continue
            try:
                h = open(p, encoding='utf-8', errors='replace').read()
            except Exception:
                continue
            if is_redirect_stub(h, rel): continue
            for u in set(EXT_A.findall(h)):
                if 'arabiccontracts.com' in u: continue
                pages.setdefault(u, set()).add(rel)
    return [{'level': 'WARN', 'code': 'EXTERNAL_SPOF',
             'msg': '%d صفحة بتشاور على نفس المصدر الخارجى' % len(v), 'url': u}
            for u, v in sorted(pages.items(), key=lambda x: -len(x[1])) if len(v) >= limit]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir'); ap.add_argument('--urls'); ap.add_argument('--base', default='https://arabiccontracts.com/')
    ap.add_argument('--csv'); ap.add_argument('--json')
    a = ap.parse_args()
    rows = []
    if a.dir:
        for root, _, files in os.walk(a.dir):
            if '/.git' in root: continue
            for f in files:
                if f.endswith('.html'):
                    p = os.path.join(root, f)
                    rel = os.path.relpath(p, a.dir).replace(os.sep, '/')
                    if is_nonpage(rel):
                        rows.append({'level': 'INFO', 'code': 'NONPAGE_SKIPPED',
                                     'msg': 'قالب بناء/ملف تحقق — متخطى', 'url': a.base + rel})
                        continue
                    h = open(p, encoding='utf-8', errors='replace').read()
                    if is_redirect_stub(h, rel):
                        rows.append({'level': 'INFO', 'code': 'REDIRECT_STUB_SKIPPED',
                                     'msg': 'صفحة تحويل — متخطاة', 'url': a.base + rel})
                        continue
                    rows += checks(a.base + rel, h)
        rows += dl_hash_checks(a.dir)
        rows += external_spof(a.dir)
        rows += jsonld_checks(a.dir)
        rows += product_offers_check(a.dir)
        rows += hreflang_check(a.dir)
    elif a.urls:
        for u in [l.strip() for l in open(a.urls) if l.strip()]:
            try:
                st, h = get(u)
                rows += checks(u, h)
            except Exception as e:
                rows.append({'level': 'ERROR', 'code': 'FETCH_FAIL', 'msg': str(e)[:80], 'url': u})
    else:
        ap.error('لازم --dir أو --urls')
    err = [r for r in rows if r['level'] == 'ERROR']
    warn = [r for r in rows if r['level'] == 'WARN']
    for r in rows[:40]:
        print('%-5s %-20s %s' % (r['level'], r['code'], r['url'][-60:]))
    print('\nERROR %d · WARN %d · INFO %d' % (len(err), len(warn), len(rows) - len(err) - len(warn)))
    if a.csv:
        with open(a.csv, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=['level', 'code', 'msg', 'url']); w.writeheader(); w.writerows(rows)
    if a.json:
        json.dump(rows, open(a.json, 'w'), ensure_ascii=False, indent=1)
    sys.exit(1 if err else 0)

if __name__ == '__main__':
    main()
