#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مزامنة أزرار التحميل مع ملفات /files/ — الملف بنفس الـslug هو المصدر الوحيد.
صفحة بلا ملف بنفس الـslug = بلا أزرار (قاعدة المالك ٨ ديسمبر: ممنوع زر من غير ملف)."""
import glob, re, os, json, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
forms = set(d['slug'] for f in glob.glob('/tmp/forms_batch*.json')+glob.glob('/tmp/hr_batch*.json') for d in json.load(open(f, encoding='utf-8')))
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:8]
STY = ('style="display:inline-flex;align-items:center;padding:8px 14px;border:1px solid %s;'
       'border-radius:8px;text-decoration:none;color:%s;font-weight:700;background:#fff"')
added = removed = 0; missing = []
for slug in sorted(forms):
    page = os.path.join(ROOT, slug + '.html')
    if not os.path.exists(page):
        missing.append(slug); continue
    h = open(page, encoding='utf-8').read()
    h = re.sub(r'<div class="egy-dl".*?</div>\s*', '', h, flags=re.S)
    btns = []
    for ext, label, bd, col in (('docx', 'تحميل ملف Word', '#2b579a', '#1d3f73'), ('pdf', 'تحميل PDF', '#d32f2f', '#a31515')):
        f = os.path.join(ROOT, 'files', '%s.%s' % (slug, ext))
        if os.path.exists(f) and os.path.getsize(f) > 0:
            btns.append('<a href="/files/%s.%s?v=%s" download %s>%s</a>' % (slug, ext, sha(f), STY % (bd, col), label))
    if btns:
        blk = ('<div class="egy-dl" style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;'
               'max-width:56rem;margin:16px auto;padding:0 16px">' + ''.join(btns) + '</div>\n')
        a = '<div id="contract-fulltext"'
        if h.count(a) != 1:
            raise SystemExit('حاوية النص مش فريدة: ' + slug)
        h = h.replace(a, blk + a, 1); added += 1
    elif 'class="egy-dl"' in open(page, encoding='utf-8').read():
        removed += 1
    open(page, 'w', encoding='utf-8').write(h)
print('أزرار مضافة/محدَّثة %d، أزرار متشالة %d، صفحات مفقودة %d' % (added, removed, len(missing)))
