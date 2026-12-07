#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""١) ?v=<hash> لروابط Word  ٢) توحيد جملة الوعد  ٣) min-width لكل جداول العقود"""
import re, glob, os, json, hashlib

os.chdir('/tmp/live4')
report = {}

# ---------- ١) نسخة في رابط التحميل ----------
cache = {}
linked = 0
pages = 0
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'src/')):
        continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    if '/files/' not in s:
        continue
    o = s

    def repl(m):
        global linked
        path = m.group(1)
        local = path.lstrip('/')
        if not os.path.exists(local):
            return m.group(0)
        if local not in cache:
            cache[local] = hashlib.sha256(open(local, 'rb').read()).hexdigest()[:8]
        linked += 1
        return 'href="/%s?v=%s"' % (path.lstrip('/'), cache[local])

    s = re.sub(r'href="(/?files/[^"?]+\.(?:docx|pdf))"', repl, s)
    s = re.sub(r'href="(/files/[^"?]+\.docx)\?v=[0-9a-f]{8}"', lambda m: m.group(0), s)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
        pages += 1
report['download_links_versioned'] = linked
report['pages_with_versioned_links'] = pages
report['distinct_files'] = len(cache)

# ---------- ٢) جملة الوعد ----------
SUBS = [
    ('نماذج بصيغة Word قابلة للتعديل قابلين للتعديل', 'نماذج بصيغة Word قابلة للتعديل'),
    ('نماذج بصيغة Word قابلة للتعديل قابلتين للتعديل', 'نماذج بصيغة Word قابلة للتعديل'),
    ('قابلين للتعديل', 'قابلة للتعديل'),
    ('قابلتين للتعديل', 'قابلة للتعديل'),
    ('بصيغة Word جاهزة للتعديل', 'بصيغة Word قابلة للتعديل'),
]
pfix = 0
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'src/')):
        continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    o = s
    for a, b in SUBS:
        s = s.replace(a, b)
    s = re.sub(r'(نماذج بصيغة Word قابلة للتعديل)\s+قابل(ة|ين|تين) للتعديل', r'\1', s)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
        pfix += 1
report['promise_pages_fixed'] = pfix

# ---------- ٣) min-width لصفحات العقود ----------
STYLE_ID = 'ft-scroll-fix'
CSS = ('<style id="%s">'
       '.ft-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:10px 0 14px;max-width:100%%}'
       '.ft-scroll .ft-table{min-width:720px;width:auto;table-layout:auto;word-break:normal;overflow-wrap:normal;margin:0}'
       '.ft-scroll .ft-table th,.ft-scroll .ft-table td{min-width:110px}'
       '#contract-fulltext table.ft-table{min-width:720px;table-layout:auto}'
       '#contract-fulltext table.ft-table th,#contract-fulltext table.ft-table td{min-width:110px}'
       '@media(max-width:520px){#contract-fulltext table.ft-table{table-layout:auto;min-width:720px}}'
       'html,body{overflow-x:hidden}'
       '</style>' % STYLE_ID)
css_pages = 0
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'src/')):
        continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    if 'ft-table' not in s:
        continue
    if STYLE_ID in s:
        # استبدل النسخة القديمة بالجديدة (فيها قواعد جداول العقود)
        s = re.sub(r'<style id="%s">[\s\S]*?</style>' % STYLE_ID, CSS, s)
    else:
        s = s.replace('</head>', CSS + '\n</head>', 1)
        css_pages += 1
    open(f, 'w', encoding='utf-8').write(s)
report['css_pages'] = css_pages
print(json.dumps(report, ensure_ascii=False, indent=1))
