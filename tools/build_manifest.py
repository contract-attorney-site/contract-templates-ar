#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يولّد manifest.json لكل بناء: slug، h1، التصنيف، عدد البنود، ومسار ملف التحميل الخاص بالصفحة أو null.
المصدر الوحيد لملف التحميل هو وجود files/<slug>.<ext> — مفيش استنتاج من صفحة تانية."""
import glob, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
forms = {}
for f in glob.glob('/tmp/forms_batch*.json')+glob.glob('/tmp/hr_batch*.json'):
    for d in json.load(open(f, encoding='utf-8')):
        forms[d['slug']] = d
out = []
for slug, d in sorted(forms.items()):
    p = os.path.join(ROOT, slug + '.html')
    if not os.path.exists(p):
        out.append(dict(slug=slug, h1=None, category=d.get('cat'), clauses=0, download=None, pdf=None, status='missing'))
        continue
    s = open(p, encoding='utf-8').read()
    m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    h1 = re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else None
    docx = '/files/%s.docx' % slug if os.path.exists(os.path.join(ROOT, 'files', slug + '.docx')) else None
    pdf = '/files/%s.pdf' % slug if os.path.exists(os.path.join(ROOT, 'files', slug + '.pdf')) else None
    _b = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>(.*?)</div>\s*<div class="b7-dl2"', s, re.S)
    _body = _b.group(1) if _b else ''
    _n = len(re.findall(r'<(?:p|h2|h3|li)[ >]', _body))
    out.append(dict(slug=slug, h1=h1, category=d.get('cat'), clauses=_n, download=docx, pdf=pdf, status='ok'))
json.dump(out, open(os.path.join(ROOT, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('manifest.json:', len(out), 'صفحة؛ بملف تحميل', sum(1 for x in out if x['download']), '؛ بلا ملف', sum(1 for x in out if not x['download']))
