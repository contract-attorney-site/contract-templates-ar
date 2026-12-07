#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re, glob, os, json
os.chdir('/tmp/live4')
SUBS = [
    ('نماذج بصيغة Word قابلة للتعديل', 'نماذج بصيغة Word قابلة للتعديل'),
    ('نماذج بصيغة Word قابلة للتعديل', 'نماذج بصيغة Word قابلة للتعديل'),
    ('بصيغة Word قابلة للتعديل', 'بصيغة Word قابلة للتعديل'),
    ('قابلة للتعديل', 'قابلة للتعديل'),
]
n = 0
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'src/')):
        continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    o = s
    for a, b in SUBS:
        s = s.replace(a, b)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
        n += 1
print(json.dumps({'pages_fixed': n}, ensure_ascii=False))

# المصدر: أدوات التوليد
src_hits = []
for f in glob.glob('tools/*.py'):
    t = open(f, encoding='utf-8', errors='ignore').read()
    if 'قابلة للتعديل' in t or 'جاهزة للتعديل' in t:
        t2 = t
        for a, b in SUBS:
            t2 = t2.replace(a, b)
        if t2 != t:
            open(f, 'w', encoding='utf-8').write(t2)
            src_hits.append(f)
print('مولّدات اتصلحت:', src_hits)
