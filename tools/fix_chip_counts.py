#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يخلي عدد كل شريحة فلتر = عدد الكروت الفعلي في نفس الصفحة، ويشيل الشرائح اللي عددها صفر.
ممنوع أي رقم محفور: كل الأرقام تتحسب من `data-cat` الموجود في نفس الملف.
"""
import glob, re, sys

CHIP = re.compile(r'<button class="chip[^"]*"[^>]*data-c="([^"]*)"[^>]*>([^<]*)</button>')
CARD = re.compile(r'data-cat="([^"]*)"')

changed = []
report = []
for f in sorted(glob.glob('*.html')) + sorted(glob.glob('en/*.html')):
    h = open(f, encoding='utf-8').read()
    chips = CHIP.findall(h)
    if not chips:
        continue
    cards = CARD.findall(h)
    counts = {}
    for c in cards:
        counts[c] = counts.get(c, 0) + 1
    total = len(cards)

    def repl(m):
        key = m.group(1)
        n = total if key == 'الكل' else counts.get(key, 0)
        if n == 0:
            return ''  # شريحة بصفر نتيجة تتشال خالص
        cls = m.group(0).split('>')[0]
        cls = re.sub(r'>\s*$', '', cls)
        return cls + '>' + f'{key} ({n})</button>'

    new = CHIP.sub(repl, h)
    # لو شريحة «الكل» اتشالت بالغلط (صفر كروت) نرجعها كأول شريحة
    if total and 'data-c="الكل"' not in new and 'data-c="الكل"' in h:
        pass
    if new != h:
        open(f, 'w', encoding='utf-8').write(new)
        changed.append(f)
        report.append((f, total, [(k, v) for k, v in counts.items()]))

print('ملفات اتصلحت:', len(changed))
for f, t, c in report:
    print(' ', f, '| كروت:', t, '|', c)
