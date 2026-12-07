#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بند 195: المقارنة على كل ملف بعد أي تعديل، ومقارنتها بخط الأساس.

    python3 tools/check_matches.py            # فحص (يفشل لو زاد النقص)
    python3 tools/check_matches.py --update   # تحديث خط الأساس بعد مطابقة مقبولة
"""
import json, subprocess, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
BASE = 'tools/match_baseline.json'
r = subprocess.run([sys.executable, 'tools/word_page_diff.py', '--json'], capture_output=True, text=True)
if r.returncode != 0:
    print('فشل تشغيل المقارنة:', r.stderr[-300:]); sys.exit(2)
rows = json.loads(r.stdout)
bad = [x for x in rows if x.get('missing') or not x.get('words_page')]
summary = {'pages': len(rows),
           'missing_words': sum(len(x.get('missing') or []) for x in rows),
           'bad': [x['slug'] for x in bad]}
print('صفحات:', summary['pages'], '| كلمات ناقصة من الصفحة:', summary['missing_words'],
      '| صفحات فاشلة:', len(bad))
for x in bad[:10]:
    print('   ✗', x['slug'], (x.get('missing') or [])[:4])
if '--update' in sys.argv:
    json.dump(summary, open(BASE, 'w'), ensure_ascii=False, indent=1); print('خط الأساس اتحدّث')
elif os.path.exists(BASE):
    old = json.load(open(BASE))
    if summary['missing_words'] > old['missing_words'] or len(summary['bad']) > len(old['bad']):
        print('تدهور عن خط الأساس:', old, '→', summary); sys.exit(1)
    print('مطابق أو أفضل من خط الأساس')
