#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import glob, os, json
os.chdir('/tmp/live4')
a = [f for f in glob.glob('**/*.html', recursive=True) if 'class="ft-scroll"' in open(f, encoding='utf-8', errors='ignore').read()]
b = [f for f in a if 'min-width:720px' in open(f, encoding='utf-8', errors='ignore').read()]
missing = [f for f in a if f not in b]
print(json.dumps({'with_ftscroll': len(a), 'with_minwidth': len(b), 'missing': len(missing), 'sample': missing[:8]}, ensure_ascii=False))
