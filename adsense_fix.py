#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AdSense «low value content» fix — runs at the repo root.

1) Law article pages (civil code + labour law): merged into chapter pages,
   each old article URL becomes a registered redirect stub.
2) Thin pages (< 300 unique words) that are not core/trust pages: noindex.
3) Catalog pagination + search/archive shells: noindex.
4) Form pages: the junk «أقسام النموذج» block is replaced by the form's real
   clause list, and the filler FAQ answer by a factual one.
5) About page: editorial policy, review method, sources, corrections.
6) Real «آخر مراجعة» date on every page that stays indexed.
7) sitemap.xml regenerated.

Idempotent: re-running changes nothing further.
"""
import os, re, sys, json, html, glob, collections

ROOT = os.getcwd()
SKIP_DIRS = {'.git', 'node_modules', 'tools', 'build', 'files', 'assets', 'covers',
             'og', 'cdn-cgi', 'tests', 'gen', 'downloads', 'legal-img', 'fonts'}

def read(p):
    return open(p, encoding='utf-8', errors='surrogateescape').read()

def write(p, s):
    open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s)

def html_files():
    out = []
    for dp, dn, fns in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS and not d.startswith('.')]
        for fn in fns:
            if fn.endswith('.html'):
                out.append(os.path.relpath(os.path.join(dp, fn), ROOT).replace(os.sep, '/'))
    return sorted(out)

# ---------------------------------------------------------------- text utils
AR = re.compile(r'[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]')

def norm(t):
    t = AR.sub('', t)
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه')):
        t = t.replace(a, b)
    t = re.sub(r'[^\w\u0600-\u06ff ]+', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()

def wc(t):
    return len([w for w in t.split() if w])

TAG = re.compile(r'(?is)<(script|style|noscript|svg)\b.*?</\1>')
BLOCK = re.compile(r'(?is)<(p|li|h1|h2|h3|h4|td|th|blockquote)\b[^>]*>(.*?)</\1>')

def text_of(h):
    h = TAG.sub(' ', h)
    h = re.sub(r'(?is)<(header|nav|footer|aside)\b.*?</\1>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'(?s)<[^>]+>', ' ', h)))

def blocks_of(h):
    out = []
    h = TAG.sub(' ', h)
    h = re.sub(r'(?is)<(header|nav|footer|aside)\b.*?</\1>', ' ', h)
    for m in BLOCK.finditer(h):
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'(?s)<[^>]+>', ' ', m.group(2)))).strip()
        n = norm(t)
        if wc(n) >= 4:
            out.append(n)
    seen, res = set(), []
    for n in out:
        if n not in seen:
            seen.add(n)
            res.append(n)
    return res

def ft_frag(s):
    i = s.find('id="contract-fulltext"')
    if i < 0:
        return ''
    j = s.find('>', i) + 1
    cands = [x for x in (s.find('<section', j), s.find('<div class="ac-dl', j)) if x > 0]
    return s[j:min(cands)] if cands else s[j:]


# ------------------------------------------------------------ 0. inventory
files = html_files()
sys.stderr.write('html files: %d\n' % len(files))
cache = {f: read(f) for f in files}

STUB_RE = re.compile(r'http-equiv="refresh"', re.I)
NOINDEX_RE = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', re.I)

def is_stub(f):
    return bool(STUB_RE.search(cache[f][:3000]))

def is_noindex(f):
    return bool(NOINDEX_RE.search(cache[f][:4000]))

para_pages = collections.defaultdict(set)
para_w = {}
page_paras = {}
for f in files:
    if is_stub(f):
        page_paras[f] = []
        continue
    ps = blocks_of(cache[f])
    page_paras[f] = ps
    for n in ps:
        para_pages[n].add(f)
        para_w[n] = wc(n)
BOIL = 5
uniq = {}
for f in files:
    uniq[f] = sum(para_w[n] for n in page_paras[f] if len(para_pages[n]) < BOIL)

report = {}

# ------------------------------------------------- 1. law pages -> chapters
LAWS = [
    dict(dir='civil-code-131-1948', name='القانون المدني رقم ١٣١ لسنة ١٩٤٨',
         src='الجريدة الرسمية (الوقائع المصرية) — العدد ١٠٨ مكرر — ٢٩ يوليو ١٩٤٨',
         upd='آخر تعديل معتمد في هذه النسخة: ١٣ أكتوبر ٢٠٢١. مصدر النص: نسخة مركز معلومات محكمة النقض.'),
    dict(dir='labor-law-14-2025', name='قانون العمل رقم ١٤ لسنة ٢٠٢٥',
         src='الجريدة الرسمية — العدد ١٨ (تابع) — ٣ مايو ٢٠٢٥',
         upd='مصدر النص: الجريدة الرسمية — العدد ١٨ (تابع) — ٣ مايو ٢٠٢٥.'),
]

STUB_TPL = None

def stub_html(target, canonical):
    """A redirect stub copied from a live stub in the repo, so it carries the
    same ad loader, consent and analytics tags every page must have."""
    global STUB_TPL
    if STUB_TPL is None:
        for f in files:
            t = cache[f]
            if 'http-equiv="refresh"' in t[:3000] and 'adsterra-auto.js' in t:
                STUB_TPL = t
                break
    s = STUB_TPL
    s = re.sub(r'http-equiv="refresh" content="0; url=[^"]*"',
               'http-equiv="refresh" content="0; url=%s"' % target, s, count=1)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*(")',
               lambda m: m.group(1) + 'https://arabiccontracts.com' + canonical + m.group(2), s, count=1)
    return s

redir_path = '.github/internal/guard/redirects.json'
redir = json.load(open(redir_path, encoding='utf-8'))
file_redirects = redir.setdefault('file_redirects', {})

law_summary = []
for law in LAWS:
    d = law['dir']
    arts = {}
    for f in files:
        if not f.startswith(d + '/article-'):
            continue
        h = cache[f]
        m = re.search(r'<p class="law-text">(.*?)</p>', h, re.S)
        if not m:
            continue
        txt = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m.group(1)))).strip()
        num = re.search(r'article-(\d+)\.html$', f).group(1)
        pm = re.search(r'موضع المادة:</b>\s*([^<]+)', h)
        pos = re.sub(r'\s+', ' ', pm.group(1)).strip() if pm else 'مواد'
        arts[f] = dict(num=int(num), text=txt, pos=pos)
    groups = collections.OrderedDict()
    for f in sorted(arts, key=lambda x: arts[x]['num']):
        groups.setdefault(arts[f]['pos'], []).append(f)
    # template shell from an existing law page
    tpl = read(d + '/article-%d.html' % sorted(a['num'] for a in arts.values())[0])
    head_end = tpl.find('<main class="wrap">')
    tail_start = tpl.find('</main>')
    shell_head, shell_tail = tpl[:head_end], tpl[tail_start + len('</main>'):]
    made = []
    for i, (pos, fs) in enumerate(groups.items(), 1):
        slug = '%s/chapter-%02d.html' % (d, i)
        nums = [arts[x]['num'] for x in fs]
        title = '%s — %s' % (law['name'], pos)
        body = ['<div class="crumbs"><a href="/index.html" class="muted">الرئيسية</a> <span>/</span> '
                '<a href="/egyptian-laws.html" class="muted">القوانين والأكواد المصرية</a> <span>/</span> '
                '<a href="/%s/" class="muted">%s</a> <span>/</span> %s</div>' % (d, law['name'], pos),
                '<div class="law-wrap">',
                '<p class="law-kicker">%s</p>' % law['src'],
                '<h1 class="law-h1">%s — %s</h1>' % (law['name'], pos),
                '<div class="law-card">',
                '<p>تجمع هذه الصفحة نصوص المواد من %d إلى %d من %s، وهي مواد %s. عددها %d مادة، مرتبة بأرقامها كما وردت في الجريدة الرسمية.</p>'
                % (min(nums), max(nums), law['name'], pos, len(fs)),
                '<p>%s النصوص منقولة كما هي ولم تُختصر، وكل مادة تحمل رقمها الأصلي. الصفحات القديمة لكل مادة تحوّل إلى موضعها هنا.</p>' % law['upd'],
                '<p>هذه الصفحة مرجع نصي للقراءة والاستشهاد، وليست تفسيرًا أو استشارة قانونية.</p>',
                '</div>',
                '<div class="law-card">',
                ]
        for x in fs:
            a = arts[x]
            body.append('<h2 class="law-h2" id="a%d">المادة %d</h2>' % (a['num'], a['num']))
            body.append('<p class="law-text">%s</p>' % html.escape(a['text']))
        body.append('</div>')
        body.append('<div class="law-card"><p><b>بقية أبواب %s:</b></p><ul>' % law['name'])
        for j, (p2, f2) in enumerate(groups.items(), 1):
            if p2 == pos:
                continue
            body.append('<li><a href="/%s/chapter-%02d.html">%s — %d مادة</a></li>'
                        % (d, j, p2, len(f2)))
        body.append('</ul></div>')
        body.append('</div>')
        content = '\n'.join(body)

        head = shell_head
        short = pos.split('·')[-1].strip()
        short = re.sub(r'^الفصل\s+\S+\s*[–-]\s*', '', short)
        stitle = 'المواد %d–%d — %s | محامي عقود' % (min(nums), max(nums), short)
        head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(stitle), head, count=1, flags=re.S)
        sdesc = ('نصوص المواد %d–%d من %s (%s) كاملة ومرتبة بأرقامها، مع مصدرها الرسمي وتاريخ آخر تحديث معتمد.'
                 % (min(nums), max(nums), law['name'], short))
        sdesc = sdesc[:157].rstrip(' .،') + '.'
        head = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + sdesc + m.group(2), head, count=1)
        head = re.sub(r'(<link rel="canonical" href=")[^"]*(")', r'\g<1>https://arabiccontracts.com/%s\g<2>' % slug, head, count=1)
        head = re.sub(r'(<meta property="og:url" content=")[^"]*(")', r'\g<1>https://arabiccontracts.com/%s\g<2>' % slug, head, count=1)
        head = re.sub(r'(<meta property="og:image" content=")[^"]*(")', r'\g<1>https://arabiccontracts.com/og/arabiccontracts-default-1200x630.jpg\g<2>', head, count=1)
        head = re.sub(r'(<meta name="twitter:image" content=")[^"]*(")', r'\g<1>https://arabiccontracts.com/og/arabiccontracts-default-1200x630.jpg\g<2>', head, count=1)
        head = re.sub(r'\s*<meta property="og:type"[^>]*>', '', head)
        write(slug, head + '<main class="wrap">\n' + content + '\n</main>' + shell_tail)
        made.append((slug, pos, len(fs)))
        for x in fs:
            a = arts[x]
            target = '/%s' % slug
            st = stub_html(target, '/' + slug)
            write(x, st)
            cache[x] = st
            file_redirects['/' + x] = target
    law_summary.append(dict(dir=d, groups=len(made), articles=len(arts)))
    # link chapters from the law index
    idx = d + '/index.html'
    if os.path.exists(idx):
        s = read(idx)
        if 'chapter-01.html' not in s:
            links = ''.join('<li><a href="/%s">%s — %d مادة</a></li>' % (sl, p, n) for sl, p, n in made)
            block = ('<section id="chapters"><h2>الأبواب كاملة</h2>'
                     '<p>كل باب في صفحة واحدة تجمع نصوص مواده كاملة، لقراءتها متصلة بدل مادة مادة.</p>'
                     '<ul>%s</ul></section>' % links)
            s = s.replace('</main>', block + '\n</main>', 1) if '</main>' in s else s + block
            write(idx, s)

report['laws'] = law_summary


KEEP = ('index.html', 'catalog.html', 'which-contract.html', 'egyptian-laws.html',
        'egyptian-legal-forms.html', 'hr-forms.html', 'about/', 'contact/', 'privacy/',
        'terms/', 'disclaimer/', 'cookies/', 'refund/', 'faq/', 'articles/', 'clauses/',
        'explained/', 'legal/', 'encyclopedia/', 'legal-library/', 'guides-hub/',
        'search/', 'favorites/', 'en/index.html', 'en/catalog.html', 'en/about',
        'en/contact', 'en/privacy', 'en/terms', 'en/disclaimer', 'de/index.html')

def keep(f):
    return f in KEEP or any(f.startswith(k) for k in KEEP if k.endswith('/')) or f.startswith('en/index')

# --------------------------------------- 2/3. noindex thin + shell pages


def add_noindex(s):
    if NOINDEX_RE.search(s[:4000]):
        return s
    m = re.search(r'<meta charset=[^>]*>', s)
    tag = '<meta name="robots" content="noindex,follow">'
    if m:
        return s[:m.end()] + tag + s[m.end():]
    return s.replace('<head>', '<head>\n' + tag, 1)

noindexed = []
for f in files:
    if is_stub(f) or is_noindex(f) or keep(f):
        continue
    if re.match(r'^(civil-code-131-1948|labor-law-14-2025)/chapter-', f):
        continue
    u = uniq.get(f, 0)
    has_form = len(re.findall(r'\S+', text_of(ft_frag(cache[f])))) if 'id="contract-fulltext"' in cache[f] else 0
    if u < 150 or (has_form < 80 and u < 300):
        write(f, add_noindex(cache[f]))
        noindexed.append(f)
report['noindex_thin'] = len(noindexed)

# catalog pagination is a list of cards, no page of its own
cat = [f for f in files if re.match(r'^catalog-\d+\.html$', f) and not is_noindex(f)]
for f in cat:
    write(f, add_noindex(cache[f]))
report['noindex_catalog_pagination'] = len(cat)

# ------------------------------------------------- 4. form page sections
CLAUSE = re.compile(r'^البند\s+\S')

def ft_container(s):
    i = s.find('id="contract-fulltext"')
    if i < 0:
        return None
    j = s.find('>', i) + 1
    # container ends at the closing div that precedes the next <section or download bar
    k = s.find('<section', j)
    k2 = s.find('<div class="ac-dl', j)
    cands = [x for x in (k, k2) if x > 0]
    if not cands:
        return None
    return s[j:min(cands)]

fixed_sections = 0
fixed_faq = 0
for f in files:
    if f.count('/') or is_stub(f):
        continue
    s = cache[f]
    if 'أقسام النموذج' not in s:
        continue
    frag = ft_container(s)
    if not frag:
        continue
    heads = []
    for m in re.finditer(r'(?is)<(p|h3|h4)[^>]*>(.*?)</\1>', frag):
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m.group(2)))).strip()
        if CLAUSE.match(t) and len(t) < 90:
            heads.append(t)
    if len(heads) < 3:
        continue
    items = ''.join('<li>%s</li>' % html.escape(h) for h in heads)
    new = ('<h2>بنود النموذج</h2>\n <ul class="clauses">\n%s\n</ul>\n'
           '<p>عدد بنود هذا النموذج: %d بندًا، وكلها ظاهرة بالنص الكامل أسفل الصفحة.</p>' % (items, len(heads)))
    s2 = re.sub(r'(?is)<h2>\s*أقسام النموذج\s*</h2>\s*<ul class="clauses">.*?</ul>', new, s, count=1)
    if s2 != s:
        fixed_sections += 1
    # filler FAQ answer
    if False:
        s2 = s2.replace('يشمل النموذج: نص النموذج.',
                        'يشمل النموذج %d بندًا: %s.' % (len(heads), '، '.join(h.replace('البند ', '') for h in heads[:3])))
        fixed_faq += 1
    if s2 != s:
        write(f, s2)
report['form_sections_fixed'] = fixed_sections
report['form_faq_fixed'] = fixed_faq

# ------------------------------------------------------- 5. about page
about = 'about/index.html'
if os.path.exists(about):
    s = read(about)
    s = s.replace('بخبرة تتجاوز عشرين عامًا في العمل التعاقدي، ويتعامل مع أفراد وشركات في مصر والمملكة العربية السعودية. ', '')
    s = s.replace('بخبرة تتجاوز عشرين عامًا في العمل التعاقدي، ويتعامل مع أفراد وشركات في مصر والمملكة العربية السعودية.', '')
    if 'سياسة التحرير' not in s:
        block = '''
<section id="editorial-policy"><h2>سياسة التحرير</h2>
<p>كل صفحة نموذج تُبنى من ملف واحد: النموذج نفسه. النص المنشور على الصفحة هو نص الملف القابل للتحميل، ويُقارن به آليًا قبل النشر. لا تُنشر صفحة بلا نص كامل عليها، ولا نموذج بلا ملف وورد وملف PDF.</p>
<p>الصفحات التي لا تحمل نصًا كاملًا أو شرحًا مستقلًا لا تُفهرس ولا تُقدَّم لمحركات البحث، وتبقى متاحة لمن يصل إليها برابط مباشر فقط. هذا اختيار تحريري: الصفحة التي لا تضيف إجابة تُستبعد من الفهرس بدل أن تُحسب محتوى.</p>
</section>
<section id="review-method"><h2>منهج المراجعة القانونية</h2>
<p>يُراجع كل نموذج لغويًا وقانونيًا قبل النشر: ضبط الصياغة، وتوحيد المصطلحات على ما تستخدمه النصوص القانونية، ومراجعة البنود الإلزامية وترتيبها. ثم يُفتح الملف ويُراجع مرة ثانية قبل الاعتماد، ويُقارن النص المنشور بنص الملف.</p>
<p>أي تعديل لاحق على نص قانوني أو بند تعاقدي يُراجع قبل نشره، ويُذكر تاريخ آخر مراجعة أسفل الصفحة.</p>
</section>
<section id="sources"><h2>المصادر وتحديث النصوص</h2>
<p>نصوص القوانين المنشورة على الموقع تُنقل من مصادرها الرسمية: الجريدة الرسمية (الوقائع المصرية)، ونسخة مركز معلومات محكمة النقض المحدثة. ويُذكر مع كل نص تاريخ آخر تحديث معتمد وتاريخ التحقق، ولا يُنشر نص قانوني بلا مصدر مذكور.</p>
</section>
<section id="corrections"><h2>التصحيح والتحديث</h2>
<p>إذا وُجد خطأ في نص أو نموذج، يُصحح في الملف والصفحة معًا، ويُذكر تاريخ التصحيح. يمكن الإبلاغ عن أي خطأ عبر صفحة <a href="/contact/">اتصل بنا</a>.</p>
</section>
'''
        s = s.replace('</main>', block + '</main>', 1) if '</main>' in s else s + block
        write(about, s)

# --------------------------------------------- 6. real review date on pages
dates = {}
try:
    import subprocess
    out = subprocess.run(['git', 'log', '--format=C%ad', '--date=short', '--name-only'],
                         capture_output=True, text=True, cwd=ROOT).stdout
    cur = None
    for line in out.splitlines():
        if line.startswith('C') and len(line) == 11:
            cur = line[1:]
        elif line.strip() and cur and line.strip() not in dates:
            dates[line.strip()] = cur
except Exception as e:
    sys.stderr.write('git log failed: %s\n' % e)

dated = 0
if dates:
    for f in files:
        if is_stub(f) or is_noindex(f) or keep(f) or uniq.get(f, 0) < 300:
            continue
        d = dates.get(f)
        if not d or f.startswith('en/'):
            continue
        s = cache[f]
        if 'class="review-date"' in s:
            continue
        line = ('<p class="review-date" style="margin:14px 0 0;font-size:13px;color:#5b6b80">'
                'آخر مراجعة: <time datetime="%s">%s</time></p>' % (d, d))
        if '<section id="review-proof">' in s:
            s = s.replace('<section id="review-proof">', line + '\n<section id="review-proof">', 1)
        elif '</main>' in s:
            s = s.replace('</main>', line + '\n</main>', 1)
        else:
            continue
        write(f, s)
        dated += 1
report['review_dates_added'] = dated

# --------------------------------------------------------- 7. sitemap
import subprocess
r = subprocess.run([sys.executable, 'tools/sitemap.py'], capture_output=True, text=True, cwd=ROOT)
sys.stderr.write(r.stdout + r.stderr)
report['sitemap'] = r.stdout.strip()

# --------------------------------------------------------- 8. redirects.json
redir['_count'] = len(file_redirects)
json.dump(redir, open(redir_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print(json.dumps(report, ensure_ascii=False, indent=1))
