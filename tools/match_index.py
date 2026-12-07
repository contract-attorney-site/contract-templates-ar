#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بند 194: جدول مرجعي صفحة ← ملف Word ← الحجم ← البصمة ← تاريخ آخر مطابقة."""
import glob, os, re, hashlib, json, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
cat = open('catalog.html', encoding='utf-8').read()
cards = re.findall(r'<article class="card" data-i="([^"]+)"', cat)
today = datetime.date.today().isoformat()
rows = []
for slug in sorted(cards):
    docx = f'files/{slug}.docx'
    page = f'{slug}.html'
    if not os.path.exists(docx):
        continue
    b = open(docx, 'rb').read()
    rows.append({'page': page if os.path.exists(page) else '(بلا صفحة)',
                 'docx': docx, 'bytes': len(b),
                 'sha256': hashlib.sha256(b).hexdigest()[:16], 'matched': today})
out = ['# جدول مرجعي: صفحة ← ملف Word', '',
       f'آخر مطابقة: {today} · عدد القوالب: {len(rows)}', '',
       '| # | الصفحة | ملف Word | الحجم (بايت) | بصمة SHA-256 (16) | آخر مطابقة |',
       '|---|---|---|---|---|---|']
for i, r in enumerate(rows, 1):
    out.append(f"| {i} | `{r['page']}` | `{r['docx']}` | {r['bytes']:,} | `{r['sha256']}` | {r['matched']} |")
open('MATCH-INDEX.md', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
json.dump(rows, open('tools/match_index.json', 'w'), ensure_ascii=False, indent=1)
print('MATCH-INDEX.md:', len(rows), 'قالب')
