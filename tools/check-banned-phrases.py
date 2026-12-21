#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""قايمة «ممنوع ترجع» — جمل اتشالت بأمر المالك وما ينفعش ترجع تانى.

كل بند هنا ليه سبب وتاريخ أمر المالك. البوابة بتفشل لو أى جملة رجعت في أى HTML.

    python3 tools/check-banned-phrases.py
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (اسم البند، نمط البحث، أمر المالك)
BANNED = [
    ('خبرة ٢٠ عامًا', r'خبرة تزيد عن (?:20|٢٠) عام', 'أمر المالك ٦ ديسمبر ٢٠٢٦ — جملة ترويجية، تتشال'),
    ('عشرين عامًا', r'عشرين عام(?:ًا|اً)?(?![ا-ي])|(?:20|٢٠)\s*عام(?:ًا|اً)?(?![ا-ي])', 'أمر المالك ٦ ديسمبر ٢٠٢٦ — رقم خبرة في نص تعريفي، يتشال'),
]


def main():
    hits = []
    for f in sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)):
        rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
        if rel.startswith(('.github/', 'en/')):
            continue
        t = open(f, encoding='utf-8', errors='replace').read()
        for name, pat, why in BANNED:
            for m in re.finditer(pat, t):
                ctx = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t[max(0, m.start() - 60):m.end() + 60]))
                hits.append((rel, name, ctx.strip()[:90]))
    print('صفحات مفحوصة: %d | بنود في القايمة: %d | مخالفات: %d'
          % (len(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)), len(BANNED), len(hits)))
    for h in hits[:10]:
        print('  ', h)
    if hits:
        print('FAIL: جملة من «ممنوع ترجع» ظهرت تانى')
        return 1
    print('OK: صفر جملة من «ممنوع ترجع»')
    return 0


if __name__ == '__main__':
    sys.exit(main())
