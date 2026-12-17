#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Batch 3: issuing-provisions page, 171 law articles merged into chapters,
noindex on tool pages."""
import os, re, json, glob, html, subprocess, sys, csv

PLAN = json.load(open('/tmp/plan2.json')) if os.path.exists('/tmp/plan2.json') else None
EMB = json.loads(r'''{"iss": ["labor-law-14-2025/issuance/article-1.html", "labor-law-14-2025/issuance/article-10.html", "labor-law-14-2025/issuance/article-11.html", "labor-law-14-2025/issuance/article-12.html", "labor-law-14-2025/issuance/article-13.html", "labor-law-14-2025/issuance/article-2.html", "labor-law-14-2025/issuance/article-3.html", "labor-law-14-2025/issuance/article-4.html", "labor-law-14-2025/issuance/article-5.html", "labor-law-14-2025/issuance/article-7.html", "labor-law-14-2025/issuance/article-8.html", "labor-law-14-2025/issuance/article-9.html"], "del": [["civil-code-131-1948/article-221.html", "/civil-code-131-1948/chapter-08.html"], ["labor-law-14-2025/article-89.html", "/labor-law-14-2025/chapter-06.html"], ["labor-law-14-2025/article-4.html", "/labor-law-14-2025/chapter-02.html"], ["civil-code-131-1948/article-428.html", "/civil-code-131-1948/chapter-18.html"], ["labor-law-14-2025/article-166.html", "/labor-law-14-2025/chapter-06.html"], ["labor-law-14-2025/article-259.html", "/labor-law-14-2025/chapter-12.html"], ["labor-law-14-2025/article-154.html", "/labor-law-14-2025/chapter-06.html"], ["labor-law-14-2025/article-135.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-143.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-181.html", "/civil-code-131-1948/chapter-04.html"], ["civil-code-131-1948/article-170.html", "/civil-code-131-1948/chapter-03.html"], ["civil-code-131-1948/article-125.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-375.html", "/civil-code-131-1948/chapter-17.html"], ["civil-code-131-1948/article-147.html", "/civil-code-131-1948/chapter-01.html"], ["labor-law-14-2025/article-121.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-105.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-439.html", "/civil-code-131-1948/chapter-18.html"], ["labor-law-14-2025/article-143.html", "/labor-law-14-2025/chapter-06.html"], ["labor-law-14-2025/article-126.html", "/labor-law-14-2025/chapter-06.html"], ["labor-law-14-2025/article-33.html", "/labor-law-14-2025/chapter-04.html"], ["labor-law-14-2025/article-87.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-558.html", "/civil-code-131-1948/chapter-24.html"], ["labor-law-14-2025/article-128.html", "/labor-law-14-2025/chapter-06.html"], ["labor-law-14-2025/article-171.html", "/labor-law-14-2025/chapter-06.html"], ["labor-law-14-2025/article-145.html", "/labor-law-14-2025/chapter-06.html"], ["labor-law-14-2025/article-247.html", "/labor-law-14-2025/chapter-10.html"], ["labor-law-14-2025/article-288.html", "/labor-law-14-2025/chapter-16.html"], ["civil-code-131-1948/article-378.html", "/civil-code-131-1948/chapter-17.html"], ["labor-law-14-2025/article-54.html", "/labor-law-14-2025/chapter-04.html"], ["civil-code-131-1948/article-100.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-218.html", "/civil-code-131-1948/chapter-08.html"], ["labor-law-14-2025/article-88.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-131.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-232.html", "/civil-code-131-1948/chapter-08.html"], ["civil-code-131-1948/article-425.html", "/civil-code-131-1948/chapter-18.html"], ["civil-code-131-1948/article-90.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-108.html", "/civil-code-131-1948/chapter-01.html"], ["labor-law-14-2025/article-250.html", "/labor-law-14-2025/chapter-10.html"], ["civil-code-131-1948/article-224.html", "/civil-code-131-1948/chapter-08.html"], ["labor-law-14-2025/article-296.html", "/labor-law-14-2025/chapter-16.html"], ["labor-law-14-2025/article-129.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-104.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-435.html", "/civil-code-131-1948/chapter-18.html"], ["civil-code-131-1948/article-323.html", "/civil-code-131-1948/chapter-15.html"], ["labor-law-14-2025/article-7.html", "/labor-law-14-2025/chapter-02.html"], ["labor-law-14-2025/article-152.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-465.html", "/civil-code-131-1948/chapter-18.html"], ["civil-code-131-1948/article-418.html", "/civil-code-131-1948/chapter-18.html"], ["civil-code-131-1948/article-598.html", "/civil-code-131-1948/chapter-24.html"], ["labor-law-14-2025/article-255.html", "/labor-law-14-2025/chapter-10.html"], ["civil-code-131-1948/article-182.html", "/civil-code-131-1948/chapter-04.html"], ["civil-code-131-1948/article-350.html", "/civil-code-131-1948/chapter-16.html"], ["civil-code-131-1948/article-619.html", "/civil-code-131-1948/chapter-24.html"], ["labor-law-14-2025/article-113.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-208.html", "/civil-code-131-1948/chapter-07.html"], ["civil-code-131-1948/article-488.html", "/civil-code-131-1948/chapter-20.html"], ["labor-law-14-2025/article-140.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-102.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-149.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-500.html", "/civil-code-131-1948/chapter-20.html"], ["civil-code-131-1948/article-386.html", "/civil-code-131-1948/chapter-17.html"], ["civil-code-131-1948/article-471.html", "/civil-code-131-1948/chapter-18.html"], ["civil-code-131-1948/article-301.html", "/civil-code-131-1948/chapter-12.html"], ["civil-code-131-1948/article-383.html", "/civil-code-131-1948/chapter-17.html"], ["labor-law-14-2025/article-168.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-106.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-174.html", "/civil-code-131-1948/chapter-03.html"], ["civil-code-131-1948/article-115.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-215.html", "/civil-code-131-1948/chapter-07.html"], ["civil-code-131-1948/article-219.html", "/civil-code-131-1948/chapter-08.html"], ["labor-law-14-2025/article-70.html", "/labor-law-14-2025/chapter-04.html"], ["civil-code-131-1948/article-507.html", "/civil-code-131-1948/chapter-21.html"], ["civil-code-131-1948/article-387.html", "/civil-code-131-1948/chapter-17.html"], ["civil-code-131-1948/article-458.html", "/civil-code-131-1948/chapter-18.html"], ["labor-law-14-2025/article-164.html", "/labor-law-14-2025/chapter-06.html"], ["labor-law-14-2025/article-57.html", "/labor-law-14-2025/chapter-04.html"], ["labor-law-14-2025/article-64.html", "/labor-law-14-2025/chapter-04.html"], ["civil-code-131-1948/article-362.html", "/civil-code-131-1948/chapter-16.html"], ["civil-code-131-1948/article-185.html", "/civil-code-131-1948/chapter-04.html"], ["labor-law-14-2025/article-78.html", "/labor-law-14-2025/chapter-05.html"], ["labor-law-14-2025/article-269.html", "/labor-law-14-2025/chapter-14.html"], ["civil-code-131-1948/article-154.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-377.html", "/civil-code-131-1948/chapter-17.html"], ["labor-law-14-2025/article-38.html", "/labor-law-14-2025/chapter-04.html"], ["labor-law-14-2025/article-147.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-686.html", "/civil-code-131-1948/chapter-27.html"], ["labor-law-14-2025/article-149.html", "/labor-law-14-2025/chapter-06.html"], ["labor-law-14-2025/article-165.html", "/labor-law-14-2025/chapter-06.html"], ["labor-law-14-2025/article-291.html", "/labor-law-14-2025/chapter-16.html"], ["labor-law-14-2025/article-104.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-519.html", "/civil-code-131-1948/chapter-21.html"], ["labor-law-14-2025/article-205.html", "/labor-law-14-2025/chapter-08.html"], ["civil-code-131-1948/article-190.html", "/civil-code-131-1948/chapter-04.html"], ["labor-law-14-2025/article-90.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-136.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-138.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-206.html", "/civil-code-131-1948/chapter-07.html"], ["civil-code-131-1948/article-489.html", "/civil-code-131-1948/chapter-20.html"], ["civil-code-131-1948/article-99.html", "/civil-code-131-1948/chapter-01.html"], ["labor-law-14-2025/article-242.html", "/labor-law-14-2025/chapter-09.html"], ["civil-code-131-1948/article-96.html", "/civil-code-131-1948/chapter-01.html"], ["labor-law-14-2025/article-216.html", "/labor-law-14-2025/chapter-08.html"], ["civil-code-131-1948/article-188.html", "/civil-code-131-1948/chapter-04.html"], ["civil-code-131-1948/article-313.html", "/civil-code-131-1948/chapter-13.html"], ["civil-code-131-1948/article-252.html", "/civil-code-131-1948/chapter-09.html"], ["civil-code-131-1948/article-89.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-151.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-134.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-234.html", "/civil-code-131-1948/chapter-09.html"], ["civil-code-131-1948/article-373.html", "/civil-code-131-1948/chapter-17.html"], ["civil-code-131-1948/article-487.html", "/civil-code-131-1948/chapter-20.html"], ["civil-code-131-1948/article-93.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-231.html", "/civil-code-131-1948/chapter-08.html"], ["civil-code-131-1948/article-241.html", "/civil-code-131-1948/chapter-09.html"], ["civil-code-131-1948/article-169.html", "/civil-code-131-1948/chapter-03.html"], ["civil-code-131-1948/article-216.html", "/civil-code-131-1948/chapter-08.html"], ["civil-code-131-1948/article-223.html", "/civil-code-131-1948/chapter-08.html"], ["labor-law-14-2025/article-132.html", "/labor-law-14-2025/chapter-06.html"], ["labor-law-14-2025/article-182.html", "/labor-law-14-2025/chapter-07.html"], ["civil-code-131-1948/article-579.html", "/civil-code-131-1948/chapter-24.html"], ["civil-code-131-1948/article-225.html", "/civil-code-131-1948/chapter-08.html"], ["civil-code-131-1948/article-204.html", "/civil-code-131-1948/chapter-07.html"], ["civil-code-131-1948/article-327.html", "/civil-code-131-1948/chapter-15.html"], ["civil-code-131-1948/article-214.html", "/civil-code-131-1948/chapter-07.html"], ["civil-code-131-1948/article-453.html", "/civil-code-131-1948/chapter-18.html"], ["labor-law-14-2025/article-76.html", "/labor-law-14-2025/chapter-05.html"], ["civil-code-131-1948/article-384.html", "/civil-code-131-1948/chapter-17.html"], ["civil-code-131-1948/article-529.html", "/civil-code-131-1948/chapter-21.html"], ["labor-law-14-2025/article-95.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-376.html", "/civil-code-131-1948/chapter-17.html"], ["civil-code-131-1948/article-146.html", "/civil-code-131-1948/chapter-01.html"], ["labor-law-14-2025/article-162.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-103.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-466.html", "/civil-code-131-1948/chapter-18.html"], ["civil-code-131-1948/article-300.html", "/civil-code-131-1948/chapter-12.html"], ["labor-law-14-2025/article-14.html", "/labor-law-14-2025/chapter-02.html"], ["civil-code-131-1948/article-419.html", "/civil-code-131-1948/chapter-18.html"], ["civil-code-131-1948/article-244.html", "/civil-code-131-1948/chapter-09.html"], ["civil-code-131-1948/article-178.html", "/civil-code-131-1948/chapter-03.html"], ["labor-law-14-2025/article-117.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-260.html", "/civil-code-131-1948/chapter-09.html"], ["civil-code-131-1948/article-459.html", "/civil-code-131-1948/chapter-18.html"], ["civil-code-131-1948/article-574.html", "/civil-code-131-1948/chapter-24.html"], ["labor-law-14-2025/article-12.html", "/labor-law-14-2025/chapter-02.html"], ["civil-code-131-1948/article-285.html", "/civil-code-131-1948/chapter-12.html"], ["civil-code-131-1948/article-213.html", "/civil-code-131-1948/chapter-07.html"], ["labor-law-14-2025/article-91.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-220.html", "/civil-code-131-1948/chapter-08.html"], ["civil-code-131-1948/article-226.html", "/civil-code-131-1948/chapter-08.html"], ["civil-code-131-1948/article-601.html", "/civil-code-131-1948/chapter-24.html"], ["civil-code-131-1948/article-385.html", "/civil-code-131-1948/chapter-17.html"], ["civil-code-131-1948/article-153.html", "/civil-code-131-1948/chapter-01.html"], ["civil-code-131-1948/article-217.html", "/civil-code-131-1948/chapter-08.html"], ["civil-code-131-1948/article-565.html", "/civil-code-131-1948/chapter-24.html"], ["labor-law-14-2025/article-167.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-381.html", "/civil-code-131-1948/chapter-17.html"], ["labor-law-14-2025/article-32.html", "/labor-law-14-2025/chapter-04.html"], ["civil-code-131-1948/article-433.html", "/civil-code-131-1948/chapter-18.html"], ["civil-code-131-1948/article-502.html", "/civil-code-131-1948/chapter-20.html"], ["labor-law-14-2025/article-256.html", "/labor-law-14-2025/chapter-11.html"], ["labor-law-14-2025/article-137.html", "/labor-law-14-2025/chapter-06.html"], ["civil-code-131-1948/article-595.html", "/civil-code-131-1948/chapter-24.html"], ["civil-code-131-1948/article-236.html", "/civil-code-131-1948/chapter-09.html"], ["labor-law-14-2025/article-294.html", "/labor-law-14-2025/chapter-16.html"], ["civil-code-131-1948/article-243.html", "/civil-code-131-1948/chapter-09.html"], ["labor-law-14-2025/article-298.html", "/labor-law-14-2025/chapter-16.html"], ["labor-law-14-2025/article-286.html", "/labor-law-14-2025/chapter-16.html"], ["labor-law-14-2025/article-289.html", "/labor-law-14-2025/chapter-16.html"], ["civil-code-131-1948/article-614.html", "/civil-code-131-1948/chapter-24.html"], ["labor-law-14-2025/article-271.html", "/labor-law-14-2025/chapter-14.html"], ["labor-law-14-2025/article-21.html", "/labor-law-14-2025/chapter-03.html"]], "tools": ["search/index.html", "favorites/index.html", "faq/index.html", "namadhij/index.html", "articles/index.html", "collections/index.html", "all-templates.html"]}''')

def read(p): return open(p, encoding='utf-8', errors='surrogateescape').read()
def write(p, s): open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s)

ISS = EMB['iss']
DEL = [(a, b) for a, b in EMB['del']]
TOOLS = EMB['tools']

# 1. issuing-provisions page
items = []
for a in ISS:
    s = read(a)
    m = re.search(r'<p class="law-text">(.*?)</p>', s, re.S)
    n = re.search(r'article-(\d+)', a).group(1)
    items.append((int(n), re.sub(r'\s+', ' ', m.group(1)).strip()))
tpl = read('labor-law-14-2025/chapter-12.html')
he = tpl.find('<main class="wrap">'); ts = tpl.find('</main>')
SHELL_HEAD, SHELL_TAIL = tpl[:he], tpl[ts + len('</main>'):]
body = ['<div class="crumbs"><a href="/index.html" class="muted">الرئيسية</a> <span>/</span> '
        '<a href="/egyptian-laws.html" class="muted">القوانين والأكواد المصرية</a> <span>/</span> '
        '<a href="/labor-law-14-2025/" class="muted">قانون العمل رقم ١٤ لسنة ٢٠٢٥</a> <span>/</span> مواد الإصدار</div>',
        '<div class="law-wrap">',
        '<p class="law-kicker">الجريدة الرسمية — العدد ١٨ (تابع) — ٣ مايو ٢٠٢٥</p>',
        '<h1 class="law-h1">قانون العمل رقم ١٤ لسنة ٢٠٢٥ — مواد الإصدار</h1>',
        '<div class="law-card">',
        '<p>مواد الإصدار هي الأحكام التي تصاحب القانون نفسه: العمل به من تاريخ محدد، وإلغاء القانون السابق، والأحكام الانتقالية التي تنظم ما وقع قبل سريانه.</p>',
        '<p>هي منفصلة عن ترقيم مواد القانون المرافق (٢٩٨ مادة)، وعددها اثنتا عشرة مادة منقولة كما وردت في الجريدة الرسمية. هذه الصفحة مرجع نصي للقراءة والاستشهاد، وليست تفسيرًا أو استشارة قانونية.</p>',
        '</div>', '<div class="law-card">']
for n, t in sorted(items):
    body.append('<h2 class="law-h2" id="i%d">المادة %d</h2>' % (n, n))
    body.append('<p class="law-text">%s</p>' % html.escape(t))
body += ['</div>', '<div class="law-card"><p><b>بقية صفحات قانون العمل رقم ١٤ لسنة ٢٠٢٥:</b></p><ul>']
for c in sorted(glob.glob('labor-law-14-2025/chapter-*.html')):
    m = re.search(r'<title>(.*?)</title>', read(c), re.S)
    body.append('<li><a href="/%s">%s</a></li>' % (c, m.group(1).split('|')[0].strip() if m else c))
body += ['</ul></div>', '</div>']
head = SHELL_HEAD
head = re.sub(r'<title>.*?</title>', '<title>مواد إصدار قانون العمل ١٤ لسنة ٢٠٢٥ | محامي عقود</title>', head, count=1, flags=re.S)
desc = 'مواد إصدار قانون العمل رقم ١٤ لسنة ٢٠٢٥: العمل بالقانون، وإلغاء القانون السابق، والأحكام الانتقالية، بنصها الكامل ومصدرها الرسمي.'
head = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), head, count=1)
head = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + 'https://arabiccontracts.com/labor-law-14-2025/issuing-provisions.html' + m.group(2), head, count=1)
head = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + 'https://arabiccontracts.com/labor-law-14-2025/issuing-provisions.html' + m.group(2), head, count=1)
write('labor-law-14-2025/issuing-provisions.html', head + '<main class="wrap">\n' + '\n'.join(body) + '\n</main>' + SHELL_TAIL)

# 2. delete the 171, repoint links
removals = []
for a, t in DEL:
    if os.path.exists(a):
        os.remove(a)
        removals.append((a, t.lstrip('/')))
for a in ISS:
    if os.path.exists(a):
        os.remove(a)
        removals.append((a, 'labor-law-14-2025/issuing-provisions.html'))
m = {'/' + a: '/' + b for a, b in removals}
nlink = 0
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'build/')):
        continue
    s = read(f); o = s
    for x, y in m.items():
        s = s.replace('href="%s"' % x, 'href="%s"' % y)
    if s != o:
        write(f, s); nlink += 1

# 3. noindex the tool pages
for f in TOOLS:
    if not os.path.exists(f):
        continue
    s = read(f)
    if re.search(r'name="robots"[^>]*noindex', s[:4000]):
        continue
    if '<head>' in s:
        s = s.replace('<head>', '<head>\n<meta name="robots" content="noindex,follow">', 1)
    write(f, s)

# 4. rebuild the redirect map from disk
rp = '.github/internal/guard/redirects.json'
red = json.load(open(rp, encoding='utf-8'))
fr = {}
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'build/')):
        continue
    h = read(f)[:4000]
    if 'http-equiv="refresh"' not in h:
        continue
    mm = re.search(r'http-equiv="refresh" content="0;\s*url=([^"]+)"', h, re.I)
    if mm:
        t = mm.group(1).strip().replace('https://arabiccontracts.com', '')
        fr['/' + f] = t if t.startswith('/') else '/' + t
red['file_redirects'] = fr
red['_count'] = len(fr) + len(red.get('path_redirects', {})) + len(red.get('host_redirects', {}))
json.dump(red, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

with open('/tmp/removals3.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['old_url', 'new_url'])
    for a, b in removals:
        w.writerow(['https://arabiccontracts.com/' + a, 'https://arabiccontracts.com/' + b])

subprocess.run([sys.executable, 'tools/sitemap.py'], check=False)
print('issuing page built; removed', len(removals), 'relinked', nlink, 'noindex tools', len(TOOLS))
