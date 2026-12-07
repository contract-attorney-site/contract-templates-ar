#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إصلاحات نصية: مسافة قبل الفاصلة، جملة التذييل المقطوعة، رابط المقالات النسبي."""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = 'يقدّم المتجر نماذج عقود ونماذج إدارية جاهزة للتحميل والتعديل، والتواصل عبر واتساب.'
stats = {'comma': 0, 'footer': 0, 'articles': 0}
for p in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
    if p.startswith((os.path.join(ROOT, 'en'), os.path.join(ROOT, 'build'), os.path.join(ROOT, 'baseline'))):
        continue
    s = open(p, encoding='utf-8').read(); o = s
    n = s.count(' ،')
    if n:
        s = s.replace(' ،', '،'); stats['comma'] += n
    if 'يقدّم المتجر،' in s:
        s = re.sub(r'يقدّم المتجر،\s*(</p>|</div>|</span>|<)', r'%s\1' % FULL, s)
        stats['footer'] += 1
    # الرابط النسبي في مقالات /articles/ كان بيطلع /articles/articles/index.html
    if 'href="articles/index.html"' in s:
        s = s.replace('href="articles/index.html"', 'href="index.html"' if os.path.dirname(os.path.relpath(p, ROOT)) == 'articles' else 'href="/articles/"')
        stats['articles'] += 1
    if s != o:
        open(p, 'w', encoding='utf-8').write(s)
print('comma spaces fixed: %d | footer completed: %d | articles links fixed: %d' % (stats['comma'], stats['footer'], stats['articles']))
