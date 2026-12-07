#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يشيل سطر الحقوق من كل الصفحات، وعنوان «نص العقد الكامل» من جوّه حاوية العقد."""
import glob, re

pages = [p for p in glob.glob('*.html') + glob.glob('*/*.html') if not p.startswith(('tools/', '.git'))]
RIGHTS = re.compile(r'\s*<p class="rights">.*?</p>', re.S)
HEAD = re.compile(r'\s*<h2 class="fulltext-h">\s*نص العقد الكامل\s*</h2>', re.S)
r_n = h_n = 0
for p in pages:
    h = open(p, encoding='utf-8').read()
    new, a = RIGHTS.subn('', h)
    new, b = HEAD.subn('', new)
    if new != h:
        open(p, 'w', encoding='utf-8').write(new)
        r_n += a; h_n += b
print('سطور حقوق اتشالت:', r_n, '| عناوين اتشالت:', h_n)
