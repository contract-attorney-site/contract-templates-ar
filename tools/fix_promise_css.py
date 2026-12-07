#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يوحّد جملة الوعد بصيغة Word + يضمن min-width لجداول .ft-scroll."""
import re, glob, os, json

os.chdir('/tmp/live4')

PROMISE_BAD = [
    'نموذج نماذج بصيغة Word قابلة للتعديل',
    'نموذج نماذج بصيغة Word قابلة للتعديل',
    'نماذج بصيغة Word قابلة للتعديل',
    'بصيغة Word قابلة للتعديل',
    'بصيغتي Word',
]
PROMISE_OK = 'نماذج بصيغة Word قابلة للتعديل'

CSS_NEEDLE = '.ft-scroll .ft-table'
CSS_RULE = '.ft-scroll .ft-table{margin:0;min-width:720px;table-layout:auto;word-break:normal;overflow-wrap:normal}'

fixed_promise = 0
fixed_css = 0
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'src/')):
        continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    o = s
    for bad in PROMISE_BAD:
        if bad in s:
            s = s.replace(bad, PROMISE_OK)
    # إزالة التكرار الناتج عن الاستبدال المتتالي
    s = re.sub(r'(%s)(\s*)(قابلة للتعديل|قابلين للتعديل)?' % re.escape(PROMISE_OK), PROMISE_OK, s)
    s = s.replace(PROMISE_OK + ' للتعديل', PROMISE_OK)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
        fixed_promise += 1
    if '.ft-scroll' in s and CSS_NEEDLE not in s:
        if '<style id="contract-fulltext-css">' in s:
            s2 = s.replace('<style id="contract-fulltext-css">',
                           '<style id="contract-fulltext-css">\n' + CSS_RULE, 1)
            open(f, 'w', encoding='utf-8').write(s2)
            fixed_css += 1

print(json.dumps({'promise_pages_fixed': fixed_promise, 'css_pages_fixed': fixed_css}, ensure_ascii=False))
