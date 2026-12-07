#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إزالة وعد PDF وكلام الشراء من واجهة المتجر — بدون لمس نص أي عقد."""
import re, glob, os, json

os.chdir('/tmp/live4')
SUBS = [
    ('بصيغتي Word و PDF', 'بصيغة Word جاهزة للتعديل'),
    ('ملفّان Word و PDF قابلان للتعديل', 'ملف Word واحد قابل للتعديل'),
    ('Word%20%D9%88%20PDF', 'Word'),
    ('Word و PDF', 'Word'),
    ('تصلك كل نسخة بصيغة Word. تشتري النسخة التي تحتاجها فقط.', 'تصلك كل نسخة بصيغة Word جاهزة للتعديل، وتحمّلها مجانًا.'),
    ('تشتري النسخة التي تحتاجها فقط.', 'تحمّل النسخة التي تحتاجها مجانًا.'),
    ('هل السعر لكل نسخة أم للنسختين؟', 'هل النموذج لكل نسخة أم للنسختين؟'),
    ('تشتري النسخة', 'تحمّل النسخة'),
]


def split_fulltext(s):
    i = s.find('<div id="contract-fulltext"')
    if i < 0:
        return s, ''
    j = s.find('</main>', i)
    if j < 0:
        j = len(s)
    return s[:i], s[i:j] + s[j:]


changed = {}
pdf_left = {}
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'src/')):
        continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    if 'PDF' not in s and 'تشتري' not in s:
        continue
    head, tail = split_fulltext(s)
    o = head
    for a, b in SUBS:
        head = head.replace(a, b)
    if head != o:
        open(f, 'w', encoding='utf-8').write(head + tail)
        changed[f] = sum(1 for a, _ in SUBS if a in o)
    rest = len(re.findall('PDF', head))
    if rest:
        pdf_left[f] = rest

print(json.dumps({'pages_changed': len(changed), 'pages_with_PDF_left_outside_fulltext': len(pdf_left),
                  'sample_left': dict(list(pdf_left.items())[:8])}, ensure_ascii=False, indent=1))
