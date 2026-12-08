#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص فروق صفحات HTML واردة: لازم الفرق يكون محصور في المسافات والنقط ووصف الميتا فقط.
أي فرق في نص بند = وقف وإبلاغ (قاعدة المالك)."""
import re, sys, glob, os
SRC = sys.argv[1]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def body(h):
    m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>(.*?)</div>\s*<div class="b7-dl2"', h, re.S)
    if not m:
        m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>(.*)', h, re.S)
    return m.group(1) if m else h
def norm(t):
    t = re.sub(r'<[^>]+>', ' ', t)
    t = re.sub(r'[.\u2026\u00b7\u0660-\u0669\d\s/\\\-_]+', ' ', t)   # نقط وأرقام ومسافات
    t = re.sub(r'[،,؛;:.]+', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()
ok = []; diff = []; missing = []
for f in sorted(glob.glob(os.path.join(SRC, '**', '*.html'), recursive=True)):
    slug = os.path.basename(f)[:-5]; tgt = os.path.join(ROOT, slug + '.html')
    if not os.path.exists(tgt): missing.append(slug); continue
    a = norm(body(open(f, encoding='utf-8').read())); b = norm(body(open(tgt, encoding='utf-8').read()))
    if a == b: ok.append(slug)
    else:
        # أول موضع اختلاف
        i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
        diff.append((slug, a[max(0,i-40):i+60], b[max(0,i-40):i+60]))
print('متطابق نصيًا:', len(ok), '| فروق نصية:', len(diff), '| صفحات مفقودة:', len(missing))
for d in diff[:8]: print(' ✗', d[0], '\n   واردة:', d[1], '\n   حالية:', d[2])
if missing: print('مفقودة:', missing[:5])
import json; json.dump({'ok': ok, 'diff': [d[0] for d in diff]}, open('/tmp/diff_result.json', 'w'), ensure_ascii=False)
