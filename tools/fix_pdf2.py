#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re, glob, os, json

os.chdir('/tmp/live4')
SUBS = [
    ('ملف Word قابل للتعديل وملف PDF للطباعة.', 'ملف Word جاهز للتعديل.'),
    ('اطبع نسخة PDF أو أرسلها', 'اطبع نسخة ورقية أو أرسلها'),
    ('نسخة PDF', 'نسخة ورقية'),
    ('PDF للطباعة', ''),
]
changed = 0
left = {}
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'src/')):
        continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    if 'PDF' not in s:
        continue
    i = s.find('<div id="contract-fulltext"')
    head, tail = (s[:i], s[i:]) if i > 0 else (s, '')
    o = head
    for a, b in SUBS:
        head = head.replace(a, b)
    if head != o:
        open(f, 'w', encoding='utf-8').write(head + tail)
        changed += 1
    if 'PDF' in head:
        left[f] = len(re.findall('PDF', head))
print(json.dumps({'changed': changed, 'pages_with_PDF_left': len(left), 'sample': dict(list(left.items())[:10])},
                 ensure_ascii=False, indent=1))
