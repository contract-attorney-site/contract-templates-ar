#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re, glob
os_dir = '/tmp/live4'
import os
os.chdir(os_dir)
bad = [f for f in glob.glob('**/*.html', recursive=True) if 'قابلة للتعديل' in open(f, encoding='utf-8', errors='ignore').read()]
good = [f for f in glob.glob('**/*.html', recursive=True) if 'نماذج بصيغة Word قابلة للتعديل' in open(f, encoding='utf-8', errors='ignore').read()]
print('صفحات فيها «قابلة للتعديل»:', len(bad))
print('صفحات فيها الصيغة السليمة:', len(good))
for f in bad[:2]:
    s = open(f, encoding='utf-8').read()
    for m in re.finditer(r'.{90}قابلة للتعديل.{40}', s):
        print(f, '|', re.sub(r'\s+', ' ', m.group(0)))
        break
for f in good[:1]:
    s = open(f, encoding='utf-8').read()
    for m in re.finditer(r'.{90}نماذج بصيغة Word قابلة للتعديل.{60}', s):
        print(f, '|', re.sub(r'\s+', ' ', m.group(0)))
        break
