#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rebuild labour-law chapter 13 (Book 4, Part 4 — safety and health) from its
three article pages, then remove those pages."""
import os, re, json, glob, html, subprocess, sys

def read(p): return open(p, encoding='utf-8', errors='surrogateescape').read()
def write(p, s): open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s)

ARTS = ['labor-law-14-2025/article-263.html', 'labor-law-14-2025/article-264.html',
        'labor-law-14-2025/article-265.html']
tpl = read('labor-law-14-2025/chapter-12.html')
head_end = tpl.find('<main class="wrap">')
tail_start = tpl.find('</main>')
SHELL_HEAD, SHELL_TAIL = tpl[:head_end], tpl[tail_start + len('</main>'):]

items = []
for a in ARTS:
    s = read(a)
    m = re.search(r'<p class="law-text">(.*?)</p>', s, re.S)
    n = re.search(r'article-(\d+)', a).group(1)
    items.append((int(n), re.sub(r'\s+', ' ', m.group(1)).strip()))

pos = 'الكتاب الرابع · الباب الرابع'
body = ['<div class="crumbs"><a href="/index.html" class="muted">الرئيسية</a> <span>/</span> '
        '<a href="/egyptian-laws.html" class="muted">القوانين والأكواد المصرية</a> <span>/</span> '
        '<a href="/labor-law-14-2025/" class="muted">قانون العمل رقم ١٤ لسنة ٢٠٢٥</a> <span>/</span> %s</div>' % pos,
        '<div class="law-wrap">',
        '<p class="law-kicker">الجريدة الرسمية — العدد ١٨ (تابع) — ٣ مايو ٢٠٢٥</p>',
        '<h1 class="law-h1">قانون العمل رقم ١٤ لسنة ٢٠٢٥ — %s</h1>' % pos,
        '<div class="law-card">',
        '<p>يضم هذا الباب مواد السلامة والصحة المهنية وتأمين بيئة العمل: المركز القومي للدراسات والبحوث في هذا المجال، والمجلس الأعلى للسلامة والصحة المهنية وتشكيله، واللجان الفرعية في المحافظات.</p>',
        '<p>عدد مواد الباب ثلاث مواد (٢٦٣–٢٦٥)، وهي منقولة كما وردت في الجريدة الرسمية ولم تُختصر. هذه الصفحة مرجع نصي للقراءة والاستشهاد، وليست تفسيرًا أو استشارة قانونية.</p>',
        '</div>', '<div class="law-card">']
for n, t in items:
    body.append('<h2 class="law-h2" id="a%d">المادة %d</h2>' % (n, n))
    body.append('<p class="law-text">%s</p>' % html.escape(t))
body += ['</div>', '<div class="law-card"><p><b>بقية أبواب قانون العمل رقم ١٤ لسنة ٢٠٢٥:</b></p><ul>']
for c in sorted(glob.glob('labor-law-14-2025/chapter-*.html')):
    m = re.search(r'<title>(.*?)</title>', read(c), re.S)
    body.append('<li><a href="/%s">%s</a></li>' % (c.replace('.html', '.html'), m.group(1).split('|')[0].strip() if m else c))
body += ['</ul></div>', '</div>']

head = SHELL_HEAD
head = re.sub(r'<title>.*?</title>', '<title>المواد 263–265 — الباب الرابع | محامي عقود</title>', head, count=1, flags=re.S)
desc = 'نصوص المواد 263–265 من قانون العمل رقم ١٤ لسنة ٢٠٢٥، الباب الرابع: السلامة والصحة المهنية وتأمين بيئة العمل، كاملة بمصدرها الرسمي.'
head = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), head, count=1)
head = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + 'https://arabiccontracts.com/labor-law-14-2025/chapter-13.html' + m.group(2), head, count=1)
head = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + 'https://arabiccontracts.com/labor-law-14-2025/chapter-13.html' + m.group(2), head, count=1)
write('labor-law-14-2025/chapter-13.html', head + '<main class="wrap">\n' + '\n'.join(body) + '\n</main>' + SHELL_TAIL)

for a in ARTS:
    if os.path.exists(a):
        os.remove(a)

# rebuild the redirect map from the files on disk
rp = '.github/internal/guard/redirects.json'
red = json.load(open(rp, encoding='utf-8'))
fr = {}
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'build/')):
        continue
    h = read(f)[:4000]
    if 'http-equiv="refresh"' not in h:
        continue
    m = re.search(r'http-equiv="refresh" content="0;\s*url=([^"]+)"', h, re.I)
    if m:
        t = m.group(1).strip().replace('https://arabiccontracts.com', '')
        fr['/' + f] = t if t.startswith('/') else '/' + t
red['file_redirects'] = fr
red['_count'] = len(fr) + len(red.get('path_redirects', {})) + len(red.get('host_redirects', {}))
json.dump(red, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
subprocess.run([sys.executable, 'tools/sitemap.py'], check=False)
print('chapter-13 rebuilt; articles removed:', len(ARTS))
